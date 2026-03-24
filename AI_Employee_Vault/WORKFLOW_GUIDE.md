# Complete Workflow Guide - Plans & Approvals

This document explains how tasks flow through the **Plans** and **Pending_Approval** directories.

---

## 📊 Complete Workflow Diagram

```
┌─────────────────┐
│  1. Task Created│ (File dropped in Drop/ or detected by Watcher)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ 2. Needs_Action │ (Task file created here)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ 3. Analysis     │ Orchestrator analyzes task complexity
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
    ▼         ▼
┌─────────┐ ┌──────────┐
│Simple   │ │Multi-Step│
│Task     │ │Task      │
└────┬────┘ └────┬─────┘
     │           │
     │           ▼
     │    ┌─────────────┐
     │    │ 4. Plans/   │ (Plan.md created)
     │    └──────┬──────┘
     │           │
     │           ▼
     │    ┌─────────────┐
     │    │ 5. Qwen     │ (Qwen processes task)
     │    └──────┬──────┘
     │           │
     └──────┬────┘
            │
            ▼
     ┌──────────────┐
     │ Approval     │
     │ Needed?      │
     └──────┬───────┘
            │
       ┌────┴────┐
       │         │
       ▼         ▼
     ┌─────┐   ┌────────────┐
     │ No  │   │ Yes        │
     └──┬──┘   └─────┬──────┘
        │            │
        │            ▼
        │     ┌──────────────────┐
        │     │ 6. Pending_      │ (Approval request created)
        │     │     Approval/    │
        │     └──────┬───────────┘
        │            │
        │            ▼
        │     ┌──────────────────┐
        │     │ 7. Human Review  │ (User moves to Approved/)
        │     └──────┬───────────┘
        │            │
        │            ▼
        │     ┌──────────────────┐
        │     │ 8. Approved/     │ (Action executed, Plan updated)
        │     └──────┬───────────┘
        │            │
        └───────┬────┘
                │
                ▼
     ┌──────────────────┐
     │ 9. Done/         │ (Task completed, logged)
     └──────────────────┘
```

---

## 📁 Directory Purposes

### **Needs_Action/**
- **Purpose**: Pending tasks awaiting processing
- **Created by**: Watchers (automatic) or users (manual)
- **Processed by**: Orchestrator + Qwen Code
- **Exits when**: Moved to Done/ after completion

### **Plans/**
- **Purpose**: Multi-step task plans
- **Created by**: Orchestrator (automatic analysis)
- **Updated by**: Qwen Code during execution
- **Status values**: `in_progress`, `approved`, `completed`, `rejected`
- **Contains**: Steps, resources, execution log

### **Pending_Approval/**
- **Purpose**: Actions requiring human approval
- **Created by**: Qwen Code (for sensitive actions)
- **Examples**: Payments > $500, emails to new contacts, social posts
- **Exits when**: User moves to Approved/ or Rejected/

### **Approved/**
- **Purpose**: User-approved actions ready for execution
- **Created by**: User (moving from Pending_Approval/)
- **Processed by**: Orchestrator (automatic)
- **Exits when**: Moved to Done/ after execution

### **Done/**
- **Purpose**: Completed tasks archive
- **Created by**: Moving files from Needs_Action/, Approved/
- **Contains**: All completed task files and approval requests

---

## 🔍 Task Analysis Logic

The orchestrator automatically determines if a task is **multi-step** based on:

### Multi-Step Indicators:
1. **Keywords**: "review and", "analyze and", "create and", "invoice", "payment", "report"
2. **Multiple actions**: More than one `[ ]` checkbox
3. **File attachments**: References to PDFs, documents
4. **Complexity**: 2+ indicators = multi-step

### Example Multi-Step Tasks:
- "Review this resume and create a summary"
- "Generate invoice and send via email"
- "Analyze expenses and categorize them"

### Example Single-Step Tasks:
- "Archive this file"
- "Delete this document"
- "Read and summarize" (single action)

---

## 📝 File Templates

### Plan.md Template
```markdown
---
created: 2026-03-23T22:00:00Z
status: in_progress
task_file: "TASK_File_Name.md"
type: plan
---

# Plan: Task Name

## Objective
*Defined by Qwen Code*

## Steps
- [ ] Step 1: Description
- [ ] Step 2: Description
- [ ] Step 3: Description

## Approval Required
Yes/No

## Resources
- Task file: `TASK_File_Name.md`
- Company Handbook: [[Company_Handbook]]

## Notes
*Add notes during execution*

---

## Execution Log
*Updated during execution*
```

### Approval Request Template
```markdown
---
type: approval_request
action: send_email
created: 2026-03-23T22:00:00Z
status: pending
task_file: "TASK_File_Name.md"
---

## Approval Request: Action Name

### Action Details
Describe what action is needed.

### Task Summary
Reference to original task.

### Risk Level
Low/Medium/High

## To Approve
Move this file to `Approved/` folder.

## To Reject
Move this file to `Rejected/` folder.
```

---

## 🚀 Usage Examples

### Example 1: Simple Task (No Plan)

```bash
# User drops file
Drop/document.txt → Needs_Action/FILE_document.txt.md

# Orchestrator runs
python scripts/orchestrator.py . --auto

# Result: Analyzed as single-step
# → No plan created
# → Qwen processes directly
# → Moved to Done/
```

### Example 2: Multi-Step Task (With Plan)

```bash
# User drops file
Drop/resume.pdf → Needs_Action/FILE_resume.pdf.md

# Orchestrator runs
python scripts/orchestrator.py . --auto

# Result: Analyzed as multi-step (indicators: 5)
# → Plan created: Plans/PLAN_FILE_resume.pdf.md
# → Qwen processes with plan
# → Task moved to Done/
# → Plan status updated to completed
```

### Example 3: Task Requiring Approval (HITL)

```bash
# Task in Needs_Action
Needs_Action/PAYMENT_Invoice_123.md

# Orchestrator runs
python scripts/orchestrator.py . --auto

# Result: Qwen creates approval request
# → Pending_Approval/APPROVAL_Payment_123.md

# User reviews and approves
move Pending_Approval/APPROVAL_Payment_123.md Approved/

# Orchestrator runs again
python scripts/orchestrator.py . --auto

# Result: Approved action executed
# → Plan status updated to "approved"
# → Action logged
# → Moved to Done/
```

---

## 📊 Status Flow

### Plan Status Values:
| Status | Meaning |
|--------|---------|
| `in_progress` | Plan created, task being processed |
| `approved` | Action approved by human |
| `completed` | Task fully completed |
| `rejected` | Action rejected by human |

### Approval Status Values:
| Status | Meaning |
|--------|---------|
| `pending` | Awaiting human review |
| `approved` | User moved to Approved/ |
| `rejected` | User moved to Rejected/ |

---

## 🔧 Commands

### Process All Tasks
```bash
.\process-tasks.bat
```

### Run Ralph Loop (Autonomous Completion)
```bash
.\ralph-loop.bat
```

### Test Complete Workflow
```bash
.\test-workflow.bat
```

### View Audit Logs
```bash
type Logs\2026-03-23.jsonl
```

---

## 📋 Checklist

### For Multi-Step Tasks:
- [ ] Task detected in Needs_Action/
- [ ] Plan.md created in Plans/
- [ ] Qwen processes task
- [ ] Plan status updated
- [ ] Task moved to Done/

### For Approval Tasks:
- [ ] Task detected in Needs_Action/
- [ ] Qwen creates approval request
- [ ] File appears in Pending_Approval/
- [ ] User reviews and moves to Approved/
- [ ] Orchestrator executes approved action
- [ ] Plan status updated to "approved"
- [ ] File moved to Done/

---

## 🎯 Best Practices

1. **Always check Plans/** for multi-step task progress
2. **Review Pending_Approval/** daily for actions needing your attention
3. **Use test-workflow.bat** to understand the complete flow
4. **Check audit logs** in Logs/ for detailed action history
5. **Update Business_Goals.md** with new objectives regularly

---

*Created for Personal AI Employee Hackathon 0 - Qwen Code Edition*
