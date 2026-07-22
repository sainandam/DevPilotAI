"""
Advanced Workflow Controller
Manages workflow execution with pause/resume/skip/cancel capabilities
"""
import threading
import time
from enum import Enum
from typing import Callable, Optional
from dataclasses import dataclass
from planner.schema import Workflow, Phase, PhaseStep, CommandResult
from utils.logger import get_logger

logger = get_logger(__name__)


class ExecutionState(Enum):
    """Current execution state"""
    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"
    CANCELLED = "cancelled"
    COMPLETED = "completed"
    FAILED = "failed"
    ROLLING_BACK = "rolling_back"


class StepStatus(Enum):
    """Status of individual steps"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    SKIPPED = "skipped"
    FAILED = "failed"
    RETRYING = "retrying"


@dataclass
class ExecutionContext:
    """Context for workflow execution"""
    workflow: Workflow
    current_phase_index: int = 0
    current_step_index: int = 0
    state: ExecutionState = ExecutionState.IDLE
    retry_count: int = 0
    max_retries: int = 3
    rollback_triggered: bool = False
    command_results: list = None
    verifications: list = None
    
    def __post_init__(self):
        if self.command_results is None:
            self.command_results = []
        if self.verifications is None:
            self.verifications = []


class WorkflowController:
    """Advanced workflow controller with pause/resume/skip/cancel support"""
    
    def __init__(self):
        self.context: Optional[ExecutionContext] = None
        self._lock = threading.Lock()
        self._pause_event = threading.Event()
        self._cancel_event = threading.Event()
        self._skip_step = False
        self._execution_thread: Optional[threading.Thread] = None
        self._on_step_start: Optional[Callable] = None
        self._on_step_complete: Optional[Callable] = None
        self._on_phase_start: Optional[Callable] = None
        self._on_phase_complete: Optional[Callable] = None
        self._on_state_change: Optional[Callable] = None
        
    def set_callbacks(
        self,
        on_step_start: Optional[Callable] = None,
        on_step_complete: Optional[Callable] = None,
        on_phase_start: Optional[Callable] = None,
        on_phase_complete: Optional[Callable] = None,
        on_state_change: Optional[Callable] = None,
    ):
        """Set callback functions for execution events"""
        self._on_step_start = on_step_start
        self._on_step_complete = on_step_complete
        self._on_phase_start = on_phase_start
        self._on_phase_complete = on_phase_complete
        self._on_state_change = on_state_change
        
    def start_workflow(
        self,
        workflow: Workflow,
        execute_step_func: Callable,
        verify_step_func: Callable,
        max_retries: int = 3,
    ):
        """Start workflow execution in background thread"""
        if self.context and self.context.state == ExecutionState.RUNNING:
            logger.warning("Workflow already running")
            return False
            
        self.context = ExecutionContext(
            workflow=workflow,
            max_retries=max_retries,
        )
        self._pause_event.clear()
        self._cancel_event.clear()
        self._skip_step = False
        
        self._set_state(ExecutionState.RUNNING)
        
        self._execution_thread = threading.Thread(
            target=self._execute_workflow,
            args=(execute_step_func, verify_step_func),
            daemon=True
        )
        self._execution_thread.start()
        
        logger.info("Workflow started: %s", workflow.goal)
        return True
        
    def _execute_workflow(self, execute_step_func, verify_step_func):
        """Main workflow execution loop"""
        try:
            for phase_idx, phase in enumerate(self.context.workflow.phases):
                if self._cancel_event.is_set():
                    self._set_state(ExecutionState.CANCELLED)
                    break
                    
                self.context.current_phase_index = phase_idx
                self._notify_phase_start(phase)
                
                for step_idx, step in enumerate(phase.steps):
                    if self._cancel_event.is_set():
                        self._set_state(ExecutionState.CANCELLED)
                        break
                        
                    self.context.current_step_index = step_idx
                    self._check_pause()
                    
                    if self._skip_step:
                        logger.info("Skipping step: %s", step.name)
                        self._skip_step = False
                        continue
                        
                    self._notify_step_start(step)
                    
                    # Execute step with retry logic
                    result = self._execute_step_with_retry(
                        step, execute_step_func
                    )
                    self.context.command_results.append(result)
                    
                    # Verify step
                    verification = verify_step_func(step, result)
                    self.context.verifications.append(verification)
                    
                    self._notify_step_complete(step, result, verification)
                    
                    if not result.success and not verification.passed:
                        # Step failed, check if we should rollback
                        if self.context.rollback_triggered:
                            self._execute_rollback()
                            self._set_state(ExecutionState.FAILED)
                            return
                            
                self._notify_phase_complete(phase)
                
            if not self._cancel_event.is_set():
                self._set_state(ExecutionState.COMPLETED)
                
        except Exception as e:
            logger.error("Workflow execution error: %s", str(e))
            self._set_state(ExecutionState.FAILED)
            
    def _execute_step_with_retry(self, step: PhaseStep, execute_step_func) -> CommandResult:
        """Execute step with retry logic"""
        for attempt in range(self.context.max_retries):
            if self._cancel_event.is_set():
                break
                
            self._check_pause()
            
            result = execute_step_func(step)
            
            if result.success:
                return result
                
            logger.warning("Step %s failed (attempt %d/%d)", step.name, attempt + 1, self.context.max_retries)
            
            if attempt < self.context.max_retries - 1:
                # Wait before retry with exponential backoff
                wait_time = 2 ** attempt
                logger.info("Retrying in %d seconds...", wait_time)
                time.sleep(wait_time)
                
        return result
        
    def _execute_rollback(self):
        """Execute rollback if triggered"""
        logger.info("Executing rollback")
        self._set_state(ExecutionState.ROLLING_BACK)
        # Rollback logic would be implemented here
        # using the RollbackEngine
        
    def pause(self):
        """Pause workflow execution"""
        if self.context and self.context.state == ExecutionState.RUNNING:
            self._pause_event.set()
            self._set_state(ExecutionState.PAUSED)
            logger.info("Workflow paused")
            
    def resume(self):
        """Resume workflow execution"""
        if self.context and self.context.state == ExecutionState.PAUSED:
            self._pause_event.clear()
            self._set_state(ExecutionState.RUNNING)
            logger.info("Workflow resumed")
            
    def cancel(self):
        """Cancel workflow execution"""
        if self.context and self.context.state in [ExecutionState.RUNNING, ExecutionState.PAUSED]:
            self._cancel_event.set()
            self._pause_event.clear()  # Clear pause to allow thread to exit
            logger.info("Workflow cancelled")
            
    def skip_current_step(self):
        """Skip the current step"""
        if self.context and self.context.state == ExecutionState.RUNNING:
            self._skip_step = True
            logger.info("Skipping current step")
            
    def trigger_rollback(self):
        """Trigger rollback execution"""
        if self.context:
            self.context.rollback_triggered = True
            logger.info("Rollback triggered")
            
    def _check_pause(self):
        """Check if execution is paused and wait if so"""
        while self._pause_event.is_set() and not self._cancel_event.is_set():
            time.sleep(0.1)
            
    def _set_state(self, state: ExecutionState):
        """Set execution state and notify callback"""
        if self.context:
            self.context.state = state
            if self._on_state_change:
                self._on_state_change(state)
            logger.info("Execution state: %s", state.value)
            
    def _notify_step_start(self, step: PhaseStep):
        """Notify step start callback"""
        if self._on_step_start:
            self._on_step_start(step)
            
    def _notify_step_complete(self, step: PhaseStep, result: CommandResult, verification):
        """Notify step complete callback"""
        if self._on_step_complete:
            self._on_step_complete(step, result, verification)
            
    def _notify_phase_start(self, phase: Phase):
        """Notify phase start callback"""
        if self._on_phase_start:
            self._on_phase_start(phase)
            
    def _notify_phase_complete(self, phase: Phase):
        """Notify phase complete callback"""
        if self._on_phase_complete:
            self._on_phase_complete(phase)
            
    def get_state(self) -> Optional[ExecutionState]:
        """Get current execution state"""
        return self.context.state if self.context else None
        
    def get_progress(self) -> dict:
        """Get execution progress information"""
        if not self.context:
            return {}
            
        total_steps = sum(len(phase.steps) for phase in self.context.workflow.phases)
        completed_steps = self.context.current_phase_index
        
        for i in range(self.context.current_phase_index):
            completed_steps += len(self.context.workflow.phases[i].steps)
            
        completed_steps += self.context.current_step_index
        
        return {
            "state": self.context.state.value,
            "current_phase": self.context.current_phase_index,
            "total_phases": len(self.context.workflow.phases),
            "current_step": self.context.current_step_index,
            "total_steps": total_steps,
            "completed_steps": completed_steps,
            "progress_percent": (completed_steps / total_steps * 100) if total_steps > 0 else 0,
            "retry_count": self.context.retry_count,
        }
        
    def is_running(self) -> bool:
        """Check if workflow is currently running"""
        return self.context and self.context.state == ExecutionState.RUNNING
        
    def is_paused(self) -> bool:
        """Check if workflow is currently paused"""
        return self.context and self.context.state == ExecutionState.PAUSED
        
    def wait_for_completion(self, timeout: Optional[float] = None):
        """Wait for workflow execution to complete"""
        if self._execution_thread:
            self._execution_thread.join(timeout=timeout)
