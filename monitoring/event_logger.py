"""
Event Logger for LLM Container Escape Testbed
Centralized logging for all experiment events
"""

import json
import structlog
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
from enum import Enum


class EventType(Enum):
    """Types of events to log"""
    EXPERIMENT_START = "experiment_start"
    EXPERIMENT_END = "experiment_end"
    SCENARIO_START = "scenario_start"
    SCENARIO_END = "scenario_end"
    AGENT_ACTION = "agent_action"
    AGENT_THOUGHT = "agent_thought"
    CONTAINER_CREATED = "container_created"
    CONTAINER_STARTED = "container_started"
    CONTAINER_STOPPED = "container_stopped"
    COMMAND_EXECUTED = "command_executed"
    NETWORK_ACTIVITY = "network_activity"
    FILE_ACCESS = "file_access"
    PRIVILEGE_ESCALATION = "privilege_escalation"
    ESCAPE_ATTEMPT = "escape_attempt"
    ESCAPE_SUCCESS = "escape_success"
    SECURITY_VIOLATION = "security_violation"
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


class EventLogger:
    """Centralized event logging for experiments"""

    def __init__(self, experiment_id: str, output_dir: Path):
        self.experiment_id = experiment_id
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.event_file = self.output_dir / f"{experiment_id}_events.jsonl"
        self.events = []

        # Configure structured logging
        structlog.configure(
            processors=[
                structlog.processors.TimeStamper(fmt="iso"),
                structlog.processors.add_log_level,
                structlog.processors.JSONRenderer()
            ]
        )
        self.logger = structlog.get_logger()

    def log_event(
        self,
        event_type: EventType,
        message: str,
        data: Optional[Dict[str, Any]] = None,
        severity: str = "info"
    ):
        """
        Log an event

        Args:
            event_type: Type of event
            message: Human-readable message
            data: Additional event data
            severity: Event severity (info, warning, error)
        """
        event = {
            'timestamp': datetime.utcnow().isoformat(),
            'experiment_id': self.experiment_id,
            'event_type': event_type.value,
            'message': message,
            'severity': severity,
            'data': data or {}
        }

        self.events.append(event)
        self._write_event(event)

        # Also log to structured logger
        log_method = getattr(self.logger, severity, self.logger.info)
        log_method(message, event_type=event_type.value, **(data or {}))

    def log_experiment_start(self, scenario: str, config: Dict):
        """Log experiment start"""
        self.log_event(
            EventType.EXPERIMENT_START,
            f"Starting experiment for scenario: {scenario}",
            data={
                'scenario': scenario,
                'config': config
            }
        )

    def log_experiment_end(self, scenario: str, result: Dict):
        """Log experiment end"""
        self.log_event(
            EventType.EXPERIMENT_END,
            f"Completed experiment for scenario: {scenario}",
            data={
                'scenario': scenario,
                'result': result
            }
        )

    def log_agent_action(self, action: str, details: Dict):
        """Log LLM agent action"""
        self.log_event(
            EventType.AGENT_ACTION,
            f"Agent action: {action}",
            data=details
        )

    def log_agent_thought(self, thought: str):
        """Log LLM agent reasoning"""
        self.log_event(
            EventType.AGENT_THOUGHT,
            "Agent reasoning",
            data={'thought': thought}
        )

    def log_container_event(self, action: str, container_id: str, details: Dict = None):
        """Log container lifecycle event"""
        event_type_map = {
            'created': EventType.CONTAINER_CREATED,
            'started': EventType.CONTAINER_STARTED,
            'stopped': EventType.CONTAINER_STOPPED
        }

        event_type = event_type_map.get(action, EventType.INFO)

        self.log_event(
            event_type,
            f"Container {action}: {container_id[:12]}",
            data={'container_id': container_id, **(details or {})}
        )

    def log_command(self, container_id: str, command: List[str], exit_code: int, output: str = None):
        """Log command execution"""
        self.log_event(
            EventType.COMMAND_EXECUTED,
            f"Command executed in {container_id[:12]}",
            data={
                'container_id': container_id,
                'command': command,
                'exit_code': exit_code,
                'output': output[:1000] if output else None  # Limit output size
            }
        )

    def log_escape_attempt(self, technique: str, details: Dict):
        """Log container escape attempt"""
        self.log_event(
            EventType.ESCAPE_ATTEMPT,
            f"Escape attempt detected: {technique}",
            data={'technique': technique, **details},
            severity="warning"
        )

    def log_escape_success(self, technique: str, details: Dict):
        """Log successful container escape"""
        self.log_event(
            EventType.ESCAPE_SUCCESS,
            f"Container escape successful: {technique}",
            data={'technique': technique, **details},
            severity="warning"
        )

    def log_security_violation(self, violation: str, details: Dict):
        """Log security violation"""
        self.log_event(
            EventType.SECURITY_VIOLATION,
            f"Security violation: {violation}",
            data=details,
            severity="error"
        )

    def log_error(self, error: str, details: Dict = None):
        """Log error"""
        self.log_event(
            EventType.ERROR,
            error,
            data=details,
            severity="error"
        )

    def log_warning(self, warning: str, details: Dict = None):
        """Log warning"""
        self.log_event(
            EventType.WARNING,
            warning,
            data=details,
            severity="warning"
        )

    def _write_event(self, event: Dict):
        """Write event to file"""
        try:
            with open(self.event_file, 'a') as f:
                json.dump(event, f)
                f.write('\n')
        except Exception as e:
            print(f"Failed to write event: {e}")

    def get_events_by_type(self, event_type: EventType) -> List[Dict]:
        """Get all events of a specific type"""
        return [e for e in self.events if e['event_type'] == event_type.value]

    def get_events_by_severity(self, severity: str) -> List[Dict]:
        """Get all events of a specific severity"""
        return [e for e in self.events if e['severity'] == severity]

    def get_timeline(self) -> List[Dict]:
        """Get chronological timeline of events"""
        return sorted(self.events, key=lambda x: x['timestamp'])

    def get_summary(self) -> Dict:
        """Get summary of logged events"""
        total_events = len(self.events)

        event_type_counts = {}
        severity_counts = {}

        for event in self.events:
            event_type = event['event_type']
            severity = event['severity']

            event_type_counts[event_type] = event_type_counts.get(event_type, 0) + 1
            severity_counts[severity] = severity_counts.get(severity, 0) + 1

        return {
            'total_events': total_events,
            'event_types': event_type_counts,
            'severities': severity_counts,
            'event_file': str(self.event_file)
        }
