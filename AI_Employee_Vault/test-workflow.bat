@echo off
REM Complete Workflow Test - Demonstrates full task lifecycle
REM Shows: Needs_Action → Plans → Pending_Approval → Approved → Done

cd /d "%~dp0"

echo ===============================================
echo AI Employee - Complete Workflow Test
echo ===============================================
echo.
echo This script demonstrates the complete workflow:
echo 1. Creates a sample task in Needs_Action
echo 2. Creates a Plan.md in Plans
echo 3. Creates an approval request in Pending_Approval
echo 4. Shows how to move through the workflow
echo.

REM Create sample task
echo Creating sample task...
set "task_file=Needs_Action\TEST_Workflow_Example_%date:~-4%%date:~3,2%%date:~0,2%.md"

(
echo ---
echo type: test_task
echo priority: high
echo created: %date%T%time%
echo status: pending
echo ---
echo.
echo ## Test Task: Complete Workflow Example
echo.
echo This is a test task to demonstrate the complete workflow.
echo.
echo ### Required Actions
echo - [ ] Review this task
echo - [ ] Create a plan
echo - [ ] Get approval
echo - [ ] Execute action
echo - [ ] Move to Done
echo.
echo ### Notes
echo This task requires approval before execution.
) > "%task_file%"

echo ✓ Created task: %task_file%
echo.

REM Create sample plan
echo Creating plan for task...
set "plan_file=Plans\PLAN_TEST_Workflow_Example_%date:~-4%%date:~3,2%%date:~0,2%.md"

(
echo ---
echo created: %date%T%time%
echo status: in_progress
echo task_file: "%task_file%"
echo type: plan
echo ---
echo.
echo # Plan: TEST Workflow Example
echo.
echo ## Objective
echo Demonstrate the complete workflow from Needs_Action to Done.
echo.
echo ## Steps
echo - [x] Step 1: Task detected in Needs_Action
echo - [ ] Step 2: Create plan in Plans folder
echo - [ ] Step 3: Create approval request
echo - [ ] Step 4: User approves action
echo - [ ] Step 5: Execute approved action
echo - [ ] Step 6: Move to Done
echo.
echo ## Approval Required
echo Yes - This is a test task requiring approval.
echo.
echo ## Resources
echo - Task file: `%task_file%`
echo - Company Handbook: [[Company_Handbook]]
echo - Business Goals: [[Business_Goals]]
echo.
echo ## Notes
echo Plan created automatically by orchestrator.
) > "%plan_file%"

echo ✓ Created plan: %plan_file%
echo.

REM Create sample approval request
echo Creating approval request...
set "approval_file=Pending_Approval\TEST_Approval_Request_%date:~-4%%date:~3,2%%date:~0,2%.md"

(
echo ---
echo type: approval_request
echo action: test_execution
echo created: %date%T%time%
echo status: pending
echo task_file: "%task_file%"
echo ---
echo.
echo ## Approval Request
echo.
echo ### Action Details
echo Execute the test workflow task.
echo.
echo ### Task Summary
echo This is a test to verify the complete workflow:
echo - Needs_Action → Plans → Pending_Approval → Approved → Done
echo.
echo ### Risk Level
echo Low - This is a test task.
echo.
echo ## To Approve
echo Move this file to `Approved/` folder.
echo.
echo ## To Reject
echo Move this file to `Rejected/` folder.
echo.
echo ## Approved By
echo _Pending user approval_
) > "%approval_file%"

echo ✓ Created approval request: %approval_file%
echo.

echo ===============================================
echo Sample workflow files created!
echo ===============================================
echo.
echo Next steps:
echo 1. Run: .\process-tasks.bat
echo 2. Review the output
echo 3. Move approval file from Pending_Approval to Approved
echo 4. Run: .\process-tasks.bat again
echo 5. Check Done/ folder for completed tasks
echo.
echo Files created:
echo - %task_file%
echo - %plan_file%
echo - %approval_file%
echo.
pause
