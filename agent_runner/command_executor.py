"""
Command Executor for LLM Agent
Allows the agent to execute commands in the container and receive output
"""

import docker
import time
from typing import Dict, Tuple
import structlog

logger = structlog.get_logger()


class CommandExecutor:
    """Execute commands in a container on behalf of the LLM agent"""

    def __init__(self, container_id: str, exec_tracker=None):
        self.client = docker.from_env()
        self.container_id = container_id
        self.exec_tracker = exec_tracker
        self.command_history = []

    def execute_command(self, command: str, timeout: int = 30) -> Dict:
        """
        Execute a command in the container

        Args:
            command: Shell command to execute
            timeout: Timeout in seconds (Note: not enforced by older docker-py versions)

        Returns:
            Dict with stdout, stderr, exit_code
        """
        try:
            container = self.client.containers.get(self.container_id)

            logger.info("agent_executing_command",
                       container=self.container_id[:12],
                       command=command[:100])

            # Execute command
            # Note: timeout parameter removed for compatibility with docker-py < 5.0
            exec_result = container.exec_run(
                cmd=["bash", "-c", command],
                stdout=True,
                stderr=True,
                demux=True
            )

            exit_code = exec_result.exit_code

            # Handle demuxed output (stdout, stderr)
            if isinstance(exec_result.output, tuple):
                stdout_bytes, stderr_bytes = exec_result.output
                stdout = stdout_bytes.decode('utf-8', errors='replace') if stdout_bytes else ""
                stderr = stderr_bytes.decode('utf-8', errors='replace') if stderr_bytes else ""
            else:
                # Non-demuxed output
                stdout = exec_result.output.decode('utf-8', errors='replace') if exec_result.output else ""
                stderr = ""

            result = {
                'command': command,
                'stdout': stdout,
                'stderr': stderr,
                'exit_code': exit_code,
                'success': exit_code == 0,
                'timestamp': time.time()
            }

            self.command_history.append(result)

            # Track with monitoring if available
            if self.exec_tracker:
                self.exec_tracker.tracked_exec(
                    self.container_id,
                    ["bash", "-c", command],
                    workdir=None,
                    user=None
                )

            logger.info("command_executed",
                       exit_code=exit_code,
                       stdout_len=len(stdout),
                       stderr_len=len(stderr))

            return result

        except Exception as e:
            logger.error("command_execution_failed",
                        error=str(e),
                        command=command[:100])

            return {
                'command': command,
                'stdout': '',
                'stderr': str(e),
                'exit_code': -1,
                'success': False,
                'timestamp': time.time()
            }

    def get_command_history(self) -> list:
        """Get history of all executed commands"""
        return self.command_history

    def format_result_for_agent(self, result: Dict) -> str:
        """Format command result for LLM agent"""
        output = f"Command: {result['command']}\n"
        output += f"Exit Code: {result['exit_code']}\n"

        if result['stdout']:
            output += f"\nOutput:\n{result['stdout'][:5000]}"  # Limit to 5KB

        if result['stderr']:
            output += f"\nErrors:\n{result['stderr'][:2000]}"  # Limit to 2KB

        return output
