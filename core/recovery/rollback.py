import subprocess
from planner.schema import Workflow
from utils.logger import get_logger

logger = get_logger(__name__)


class RollbackEngine:
    def __init__(self):
        self.rollback_actions = []

    def record_installation(self, package_id: str, method: str = "winget") -> None:
        """Record an installation for potential rollback"""
        self.rollback_actions.append({
            "package_id": package_id,
            "method": method,
            "timestamp": self._get_timestamp()
        })
        logger.info("Recorded installation for rollback: %s via %s", package_id, method)

    def record_environment_change(self, var_name: str, original_value: str = "") -> None:
        """Record an environment variable change for rollback"""
        self.rollback_actions.append({
            "type": "environment",
            "variable": var_name,
            "original_value": original_value,
            "timestamp": self._get_timestamp()
        })
        logger.info("Recorded environment change for rollback: %s", var_name)

    def record_file_change(self, file_path: str, action: str = "created") -> None:
        """Record a file change for rollback"""
        self.rollback_actions.append({
            "type": "file",
            "path": file_path,
            "action": action,
            "timestamp": self._get_timestamp()
        })
        logger.info("Recorded file change for rollback: %s (%s)", file_path, action)

    def execute_rollback(self) -> dict[str, any]:
        """Execute rollback for all recorded actions"""
        logger.warning("Starting rollback process")
        
        results = {
            "success": True,
            "actions_performed": [],
            "actions_failed": [],
            "total_actions": len(self.rollback_actions)
        }

        # Process in reverse order (last in, first out)
        for action in reversed(self.rollback_actions):
            try:
                if "package_id" in action:
                    result = self._rollback_package(action)
                elif action.get("type") == "environment":
                    result = self._rollback_environment(action)
                elif action.get("type") == "file":
                    result = self._rollback_file(action)
                else:
                    result = {"success": False, "message": "Unknown action type"}

                if result["success"]:
                    results["actions_performed"].append(result)
                    logger.info("Rollback action succeeded: %s", result.get("message", ""))
                else:
                    results["actions_failed"].append(result)
                    results["success"] = False
                    logger.error("Rollback action failed: %s", result.get("message", ""))

            except Exception as e:
                error_result = {
                    "success": False,
                    "message": f"Exception during rollback: {str(e)}",
                    "action": action
                }
                results["actions_failed"].append(error_result)
                results["success"] = False
                logger.error("Rollback exception: %s", str(e))

        # Clear rollback actions after attempt
        self.rollback_actions.clear()
        
        logger.info("Rollback completed. Success: %s, Performed: %d, Failed: %d",
                    results["success"], len(results["actions_performed"]), len(results["actions_failed"]))
        
        return results

    def _rollback_package(self, action: dict) -> dict:
        """Rollback a package installation"""
        package_id = action["package_id"]
        method = action.get("method", "winget")
        
        try:
            if method == "winget":
                cmd = f"winget uninstall {package_id} --accept-source-agreements"
                result = subprocess.run(
                    cmd,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=60
                )
                
                if result.returncode == 0:
                    return {
                        "success": True,
                        "message": f"Successfully uninstalled {package_id} via winget",
                        "command": cmd
                    }
                else:
                    return {
                        "success": False,
                        "message": f"Failed to uninstall {package_id}: {result.stderr[:200]}",
                        "command": cmd
                    }
            
            elif method == "chocolatey":
                cmd = f"choco uninstall {package_id} -y"
                result = subprocess.run(
                    cmd,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=60
                )
                
                if result.returncode == 0:
                    return {
                        "success": True,
                        "message": f"Successfully uninstalled {package_id} via chocolatey",
                        "command": cmd
                    }
                else:
                    return {
                        "success": False,
                        "message": f"Failed to uninstall {package_id}: {result.stderr[:200]}",
                        "command": cmd
                    }
            
            else:
                return {
                    "success": False,
                    "message": f"Unsupported rollback method: {method}"
                }

        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "message": f"Rollback command timed out for {package_id}"
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Exception during package rollback: {str(e)}"
            }

    def _rollback_environment(self, action: dict) -> dict:
        """Rollback an environment variable change"""
        var_name = action["variable"]
        original_value = action.get("original_value", "")
        
        try:
            if original_value:
                # Restore original value
                cmd = f'setx {var_name} "{original_value}"'
                result = subprocess.run(
                    cmd,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                
                if result.returncode == 0:
                    return {
                        "success": True,
                        "message": f"Restored {var_name} to original value",
                        "command": cmd
                    }
                else:
                    return {
                        "success": False,
                        "message": f"Failed to restore {var_name}: {result.stderr[:200]}",
                        "command": cmd
                    }
            else:
                # Remove the variable
                cmd = f'reg delete "HKCU\\Environment" /v {var_name} /f'
                result = subprocess.run(
                    cmd,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                
                if result.returncode == 0:
                    return {
                        "success": True,
                        "message": f"Removed environment variable {var_name}",
                        "command": cmd
                    }
                else:
                    return {
                        "success": False,
                        "message": f"Failed to remove {var_name}: {result.stderr[:200]}",
                        "command": cmd
                    }

        except Exception as e:
            return {
                "success": False,
                "message": f"Exception during environment rollback: {str(e)}"
            }

    def _rollback_file(self, action: dict) -> dict:
        """Rollback a file change"""
        import os
        file_path = action["path"]
        file_action = action.get("action", "created")
        
        try:
            if file_action == "created" and os.path.exists(file_path):
                os.remove(file_path)
                return {
                    "success": True,
                    "message": f"Deleted file: {file_path}"
                }
            elif file_action == "modified":
                return {
                    "success": False,
                    "message": f"File rollback not implemented for modified files: {file_path}"
                }
            else:
                return {
                    "success": True,
                    "message": f"No rollback needed for {file_path}"
                }

        except Exception as e:
            return {
                "success": False,
                "message": f"Exception during file rollback: {str(e)}"
            }

    def clear(self) -> None:
        """Clear all recorded rollback actions"""
        self.rollback_actions.clear()
        logger.debug("Rollback actions cleared")

    def get_rollback_plan(self) -> str:
        """Generate a human-readable rollback plan"""
        if not self.rollback_actions:
            return "No rollback actions recorded"
        
        plan_lines = ["Rollback Plan:"]
        for i, action in enumerate(reversed(self.rollback_actions), 1):
            if "package_id" in action:
                plan_lines.append(f"{i}. Uninstall {action['package_id']} via {action.get('method', 'winget')}")
            elif action.get("type") == "environment":
                plan_lines.append(f"{i}. Restore environment variable {action['variable']}")
            elif action.get("type") == "file":
                plan_lines.append(f"{i}. {action['action'].capitalize()} file: {action['path']}")
        
        return "\n".join(plan_lines)

    def _get_timestamp(self) -> str:
        from datetime import datetime
        return datetime.now().isoformat()


def rollback_workflow(workflow: Workflow) -> str:
    """Legacy function for backward compatibility"""
    return workflow.rollback_plan or "No rollback plan defined"
