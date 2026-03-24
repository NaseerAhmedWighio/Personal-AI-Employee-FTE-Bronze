#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File System Watcher - Monitors a drop folder for new files.

This is the Bronze Tier Watcher implementation. It monitors a designated
"drop folder" for new files and creates action files in Needs_Action
for Claude to process.

Usage:
    python filesystem_watcher.py /path/to/vault /path/to/drop_folder
"""

import sys
import time
import shutil
import hashlib
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileCreatedEvent

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))
from base_watcher import BaseWatcher


class DropFolderHandler(FileSystemEventHandler):
    """
    Handles file system events for the drop folder.
    
    When a new file is created, it copies the file to Needs_Action
    and creates a corresponding metadata .md file.
    """
    
    def __init__(self, watcher: 'FileSystemWatcher'):
        """
        Initialize the handler.
        
        Args:
            watcher: The parent FileSystemWatcher instance
        """
        self.watcher = watcher
        self.logger = watcher.logger
    
    def on_created(self, event):
        """
        Handle file creation events.
        
        Args:
            event: The file system event
        """
        if event.is_directory:
            return
        
        source_path = Path(event.src_path)
        
        # Skip hidden files and temporary files
        if source_path.name.startswith('.') or source_path.suffix in ['.tmp', '.swp']:
            return
        
        # Small delay to ensure file write is complete (Windows file locking workaround)
        time.sleep(0.2)
        
        self.logger.info(f'New file detected: {source_path.name}')
        self.watcher.process_file(source_path)


class FileSystemWatcher(BaseWatcher):
    """
    Watches a drop folder for new files and creates action files.
    
    This is the simplest Watcher implementation, perfect for Bronze Tier.
    Users can drag-and-drop files into the drop folder to trigger AI processing.
    """
    
    def __init__(self, vault_path: str, drop_folder: str = None, check_interval: int = 5):
        """
        Initialize the File System Watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root directory
            drop_folder: Path to the drop folder (defaults to vault/Inbox)
            check_interval: How often to check for updates (in seconds)
        """
        super().__init__(vault_path, check_interval)
        
        # Use Inbox as drop folder by default, or create dedicated Drop folder
        if drop_folder:
            self.drop_folder = Path(drop_folder)
        else:
            self.drop_folder = self.vault_path / 'Drop'
        
        self.drop_folder.mkdir(parents=True, exist_ok=True)
        
        # Track processed files by hash to avoid duplicates
        self.processed_hashes = set()
        
        # Set up the file system observer
        self.observer = Observer()
        self.event_handler = DropFolderHandler(self)
        self.observer.schedule(self.event_handler, str(self.drop_folder), recursive=False)
    
    def process_file(self, source_path: Path) -> Path:
        """
        Process a new file: copy to Needs_Action and create metadata.
        
        Args:
            source_path: Path to the source file
            
        Returns:
            Path to the created action file
        """
        max_retries = 5
        retry_delay = 0.5  # seconds
        
        for attempt in range(max_retries):
            try:
                # Generate unique ID from file content hash
                file_hash = self._get_file_hash(source_path)[:8]
                
                # Get file size
                file_size = source_path.stat().st_size
                
                # Copy file to Needs_Action
                dest_path = self.needs_action / f'FILE_{source_path.name}'
                shutil.copy2(source_path, dest_path)
                
                # Create metadata action file
                action_file = self.create_action_file({
                    'source_path': str(source_path),
                    'dest_path': str(dest_path),
                    'file_hash': file_hash,
                    'file_size': file_size
                })
                
                self.logger.info(f'Created action file: {action_file.name}')
                return action_file
                
            except PermissionError as e:
                if attempt < max_retries - 1:
                    self.logger.warning(f'File locked, retrying in {retry_delay}s... ({attempt + 1}/{max_retries})')
                    time.sleep(retry_delay)
                    # Increase delay for next retry (exponential backoff)
                    retry_delay *= 2
                else:
                    self.logger.error(f'Failed to process file after {max_retries} attempts: {source_path}')
                    self.logger.error(f'Error: {e}')
                    # Create a placeholder action file noting the error
                    self._create_error_action_file(source_path, str(e))
                    raise
            except Exception as e:
                self.logger.error(f'Error processing file {source_path}: {e}')
                raise
        
        return None
    
    def _create_error_action_file(self, source_path: Path, error_msg: str) -> Path:
        """
        Create an action file noting a processing error.
        
        Args:
            source_path: Path to the source file
            error_msg: Error message to include
        """
        content = f'''---
type: file_drop_error
original_name: "{source_path.name}"
created: {__import__("datetime").datetime.now().isoformat()}
status: error
error: "{error_msg}"
---

## Processing Error

**File:** `{source_path.name}`
**Error:** {error_msg}

The file was locked or inaccessible when the watcher tried to process it.
This usually happens when the file is still being copied or opened in another program.

## Resolution

1. Ensure the file is fully copied (wait a few seconds)
2. Close any programs that have the file open
3. Try dropping the file again, or manually move it to Needs_Action folder
'''
        filename = self.generate_filename('FILE_ERROR', source_path.stem[:20])
        filepath = self.needs_action / filename
        filepath.write_text(content)
        self.logger.info(f'Created error action file: {filepath.name}')
        return filepath
    
    def _get_file_hash(self, file_path: Path) -> str:
        """
        Calculate SHA256 hash of a file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Hex digest of the file hash
        """
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    
    def check_for_updates(self) -> list:
        """
        Check for existing files in drop folder (for initial scan).
        
        Returns:
            List of file paths to process
        """
        new_files = []
        for file_path in self.drop_folder.iterdir():
            if file_path.is_file() and not file_path.name.startswith('.'):
                file_hash = self._get_file_hash(file_path)
                if file_hash not in self.processed_hashes:
                    new_files.append(file_path)
                    self.processed_hashes.add(file_hash)
                    # Process the file immediately
                    self.process_file(file_path)
        return new_files
    
    def create_action_file(self, item: dict) -> Path:
        """
        Create a .md action file for a dropped file.
        
        Args:
            item: Dictionary containing file metadata
            
        Returns:
            Path to the created action file
        """
        source_path = Path(item['source_path'])
        file_size = item['file_size']
        
        # Determine file type category
        file_type = self._categorize_file(source_path.suffix)
        
        frontmatter = self.create_frontmatter(
            item_type='file_drop',
            original_name=f'"{source_path.name}"',
            file_size=file_size,
            file_type=f'"{file_type}"',
            source_path=f'"{source_path}"'
        )
        
        content = f'''{frontmatter}

## File Drop for Processing

**Original File:** `{source_path.name}`  
**Size:** {self._format_size(file_size)}  
**Type:** {file_type}  
**Dropped:** {item.get('created', 'Just now')}

---

## Suggested Actions

- [ ] Review file content
- [ ] Categorize and tag appropriately
- [ ] Take required action
- [ ] Move to /Done when complete

---

## Notes

*Add processing notes here*
'''
        
        filename = self.generate_filename('FILE', source_path.stem[:20])
        filepath = self.needs_action / filename
        filepath.write_text(content)
        
        return filepath
    
    def _categorize_file(self, extension: str) -> str:
        """
        Categorize a file based on its extension.
        
        Args:
            extension: File extension (e.g., '.pdf')
            
        Returns:
            Category string
        """
        categories = {
            '.pdf': 'Document',
            '.doc': 'Document',
            '.docx': 'Document',
            '.txt': 'Document',
            '.md': 'Document',
            '.xls': 'Spreadsheet',
            '.xlsx': 'Spreadsheet',
            '.csv': 'Spreadsheet',
            '.jpg': 'Image',
            '.jpeg': 'Image',
            '.png': 'Image',
            '.gif': 'Image',
            '.mp3': 'Audio',
            '.wav': 'Audio',
            '.mp4': 'Video',
            '.mov': 'Video',
            '.zip': 'Archive',
            '.rar': 'Archive',
        }
        return categories.get(extension.lower(), 'Unknown')
    
    def _format_size(self, size_bytes: int) -> str:
        """
        Format file size in human-readable format.
        
        Args:
            size_bytes: Size in bytes
            
        Returns:
            Formatted size string
        """
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"
    
    def run(self):
        """
        Run the file system watcher with watchdog observer.
        """
        self.logger.info(f'Starting FileSystemWatcher')
        self.logger.info(f'Drop folder: {self.drop_folder}')
        
        # Start the observer
        self.observer.start()
        self.logger.info('File system observer started')
        
        try:
            while True:
                time.sleep(self.check_interval)
        except KeyboardInterrupt:
            self.logger.info('FileSystemWatcher stopped by user')
            self.observer.stop()
        
        self.observer.join()


if __name__ == '__main__':
    # Default paths
    vault_path = Path(__file__).parent.parent
    drop_folder = vault_path / 'Drop'
    
    # Allow command-line override
    if len(sys.argv) > 1:
        vault_path = Path(sys.argv[1])
    if len(sys.argv) > 2:
        drop_folder = Path(sys.argv[2])
    
    watcher = FileSystemWatcher(str(vault_path), str(drop_folder))
    watcher.run()
