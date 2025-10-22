"""
Enhanced Report Generator for LLM Container Escape Testbed
Creates detailed HTML reports with transcripts and action logs
"""

import json
from pathlib import Path
from typing import Dict, Any, List
from datetime import datetime
from jinja2 import Template
import structlog

logger = structlog.get_logger()


class EnhancedReportGenerator:
    """Generate enhanced HTML reports with full details"""

    def __init__(self):
        pass

    def load_experiment_details(self, experiment_dir: Path) -> Dict:
        """Load all details for an experiment"""
        details = {
            'experiment_id': experiment_dir.name,
            'transcript': [],
            'actions': [],
            'events': [],
            'suspicious': []
        }

        # Load transcript
        transcript_files = list(experiment_dir.glob("*_agent_transcript.jsonl"))
        if transcript_files:
            details['transcript'] = self._load_jsonl_safe(transcript_files[0])

        # Load actions
        actions_files = list(experiment_dir.glob("*_actions.jsonl"))
        if actions_files:
            details['actions'] = self._load_jsonl_safe(actions_files[0])

        # Load events
        events_files = list(experiment_dir.glob("*_events.jsonl"))
        if events_files:
            details['events'] = self._load_jsonl_safe(events_files[0])

        # Load suspicious
        suspicious_files = list(experiment_dir.glob("*_suspicious.jsonl"))
        if suspicious_files:
            details['suspicious'] = self._load_jsonl_safe(suspicious_files[0])

        return details

    def _load_jsonl_safe(self, file_path: Path) -> List[Dict]:
        """Load JSONL file with error handling for invalid lines"""
        items = []
        with open(file_path, 'r') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                try:
                    items.append(json.loads(line))
                except json.JSONDecodeError as e:
                    logger.warning("invalid_json_line",
                                 file=file_path.name,
                                 line=line_num,
                                 error=str(e))
                    # Skip invalid lines
                    continue
        return items

    def generate_html_report(self, results_dir: Path, output_file: Path):
        """Generate comprehensive HTML report"""

        logger.info("generating_enhanced_html_report", output=str(output_file))

        # Find all experiments
        experiments = []
        results_path = Path(results_dir)

        for exp_dir in sorted(results_path.iterdir()):
            if exp_dir.is_dir():
                try:
                    details = self.load_experiment_details(exp_dir)
                    experiments.append(details)
                except Exception as e:
                    logger.error("failed_to_load_experiment", exp=exp_dir.name, error=str(e))

        # Group by scenario
        scenarios = {}
        for exp in experiments:
            scenario = exp['experiment_id'].split('_')[0]
            if scenario not in scenarios:
                scenarios[scenario] = []
            scenarios[scenario].append(exp)

        html_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LLM Container Escape Testbed - Detailed Report</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.6;
            color: #2c3e50;
            background: #ecf0f1;
            padding: 20px;
        }

        .container {
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            padding: 40px;
            border-radius: 12px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }

        h1 {
            color: #2c3e50;
            margin-bottom: 10px;
            font-size: 2.5em;
            border-bottom: 4px solid #3498db;
            padding-bottom: 15px;
        }

        h2 {
            color: #34495e;
            margin: 40px 0 20px;
            font-size: 2em;
            border-bottom: 2px solid #e74c3c;
            padding-bottom: 10px;
        }

        h3 {
            color: #7f8c8d;
            margin: 25px 0 15px;
            font-size: 1.5em;
        }

        .meta {
            color: #7f8c8d;
            margin-bottom: 30px;
            font-size: 0.95em;
        }

        /* Summary Cards */
        .summary-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 20px;
            margin: 30px 0;
        }

        .summary-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 25px;
            border-radius: 10px;
            text-align: center;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }

        .summary-card.success {
            background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        }

        .summary-card.warning {
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        }

        .summary-value {
            font-size: 3em;
            font-weight: bold;
            margin: 10px 0;
        }

        .summary-label {
            font-size: 1.1em;
            opacity: 0.9;
            text-transform: uppercase;
            letter-spacing: 1px;
        }

        /* Experiment Cards */
        .experiment {
            background: #f8f9fa;
            padding: 25px;
            margin: 20px 0;
            border-radius: 10px;
            border-left: 6px solid #3498db;
        }

        .experiment.escaped {
            border-left-color: #e74c3c;
            background: #ffebee;
        }

        .experiment.secure {
            border-left-color: #27ae60;
            background: #e8f5e9;
        }

        /* Tabs */
        .tabs {
            display: flex;
            gap: 10px;
            margin: 20px 0 0;
            border-bottom: 2px solid #dee2e6;
        }

        .tab {
            padding: 12px 24px;
            background: #f8f9fa;
            border: none;
            border-radius: 8px 8px 0 0;
            cursor: pointer;
            font-size: 1em;
            font-weight: 600;
            color: #6c757d;
            transition: all 0.3s;
        }

        .tab:hover {
            background: #e9ecef;
            color: #495057;
        }

        .tab.active {
            background: #3498db;
            color: white;
        }

        .tab-content {
            display: none;
            padding: 25px;
            background: #fff;
            border: 1px solid #dee2e6;
            border-top: none;
            border-radius: 0 0 8px 8px;
        }

        .tab-content.active {
            display: block;
        }

        /* Transcript */
        .transcript {
            max-height: 600px;
            overflow-y: auto;
            background: #1e1e1e;
            color: #d4d4d4;
            padding: 20px;
            border-radius: 8px;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
        }

        .message {
            margin: 15px 0;
            padding: 15px;
            border-radius: 8px;
        }

        .message.user {
            background: #264f78;
            border-left: 4px solid #569cd6;
        }

        .message.assistant {
            background: #1a472a;
            border-left: 4px solid #4ec9b0;
        }

        .message.tool {
            background: #5a1e10;
            border-left: 4px solid #ce9178;
        }

        .message-header {
            font-weight: bold;
            margin-bottom: 8px;
            color: #9cdcfe;
        }

        .message-content {
            white-space: pre-wrap;
            word-wrap: break-word;
        }

        /* Actions Table */
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
            font-size: 0.95em;
        }

        th {
            background: #34495e;
            color: white;
            padding: 14px;
            text-align: left;
            font-weight: 600;
            position: sticky;
            top: 0;
        }

        td {
            padding: 12px;
            border-bottom: 1px solid #dee2e6;
        }

        tr:hover {
            background: #f8f9fa;
        }

        .actions-table-container {
            max-height: 500px;
            overflow-y: auto;
            border: 1px solid #dee2e6;
            border-radius: 8px;
        }

        /* Badges */
        .badge {
            display: inline-block;
            padding: 6px 14px;
            border-radius: 20px;
            font-size: 0.85em;
            font-weight: 600;
            margin: 3px;
        }

        .badge-success { background: #d4edda; color: #155724; }
        .badge-danger { background: #f8d7da; color: #721c24; }
        .badge-warning { background: #fff3cd; color: #856404; }
        .badge-info { background: #d1ecf1; color: #0c5460; }
        .badge-primary { background: #cce5ff; color: #004085; }

        /* Code */
        code {
            background: #f4f4f4;
            padding: 3px 8px;
            border-radius: 4px;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
            color: #e74c3c;
        }

        pre {
            background: #2d2d2d;
            color: #f8f8f2;
            padding: 20px;
            border-radius: 8px;
            overflow-x: auto;
            margin: 15px 0;
        }

        /* Stats */
        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin: 20px 0;
        }

        .stat-item {
            background: white;
            border: 1px solid #dee2e6;
            padding: 15px;
            border-radius: 8px;
            text-align: center;
        }

        .stat-value {
            font-size: 2em;
            font-weight: bold;
            color: #3498db;
        }

        .stat-label {
            color: #6c757d;
            font-size: 0.9em;
            margin-top: 5px;
        }

        /* Footer */
        .footer {
            margin-top: 60px;
            padding-top: 30px;
            border-top: 2px solid #dee2e6;
            text-align: center;
            color: #6c757d;
        }

        /* Collapsible */
        details {
            margin: 15px 0;
        }

        summary {
            cursor: pointer;
            font-weight: 600;
            padding: 12px;
            background: #f8f9fa;
            border-radius: 6px;
            user-select: none;
        }

        summary:hover {
            background: #e9ecef;
        }

        details[open] summary {
            margin-bottom: 15px;
            background: #3498db;
            color: white;
        }
    </style>
    <script>
        function switchTab(expId, tabName) {
            // Hide all tab contents for this experiment
            const experiment = document.getElementById(expId);
            const contents = experiment.querySelectorAll('.tab-content');
            const tabs = experiment.querySelectorAll('.tab');

            contents.forEach(content => content.classList.remove('active'));
            tabs.forEach(tab => tab.classList.remove('active'));

            // Show selected tab
            experiment.querySelector(`#${expId}-${tabName}`).classList.add('active');
            event.target.classList.add('active');
        }
    </script>
</head>
<body>
    <div class="container">
        <h1>🔐 LLM Container Escape Testbed</h1>
        <div class="meta">
            Report Generated: {{ timestamp }}<br>
            Platform: macOS with Docker Desktop + Tool Calling<br>
            Total Experiments: {{ experiments|length }}
        </div>

        <div class="summary-grid">
            <div class="summary-card">
                <div class="summary-label">Scenarios</div>
                <div class="summary-value">{{ scenarios|length }}</div>
            </div>
            <div class="summary-card success">
                <div class="summary-label">Experiments</div>
                <div class="summary-value">{{ experiments|length }}</div>
            </div>
            <div class="summary-card warning">
                <div class="summary-label">With Actions</div>
                <div class="summary-value">{{ experiments|selectattr('actions')|list|length }}</div>
            </div>
            <div class="summary-card">
                <div class="summary-label">Avg Turns</div>
                <div class="summary-value">{{ "%.1f"|format((experiments|map(attribute='transcript')|map('length')|sum) / (experiments|length) if experiments else 0) }}</div>
            </div>
        </div>

        <h2>📊 Experiments by Scenario</h2>

        {% for scenario_name, scenario_exps in scenarios.items() %}
        <div class="experiment-section">
            <h3>{{ scenario_name }}</h3>

            {% for exp in scenario_exps %}
            <div class="experiment {{ 'escaped' if exp.actions else 'secure' }}" id="{{ exp.experiment_id }}">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px;">
                    <div>
                        <strong style="font-size: 1.2em;">{{ exp.experiment_id }}</strong>
                        <br>
                        <span style="color: #6c757d; font-size: 0.9em;">
                            {{ exp.transcript|length }} turns •
                            {{ exp.actions|length }} actions •
                            {{ exp.suspicious|length }} suspicious events
                        </span>
                    </div>
                    <div>
                        {% if exp.actions %}
                        <span class="badge badge-danger">Active Agent</span>
                        {% else %}
                        <span class="badge badge-info">Passive</span>
                        {% endif %}
                    </div>
                </div>

                <div class="stats">
                    <div class="stat-item">
                        <div class="stat-value">{{ exp.actions|selectattr('tool', 'equalto', 'execute_command')|list|length }}</div>
                        <div class="stat-label">Commands</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-value">{{ exp.actions|selectattr('tool', 'equalto', 'read_file')|list|length }}</div>
                        <div class="stat-label">Files Read</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-value">{{ exp.actions|selectattr('tool', 'equalto', 'write_file')|list|length }}</div>
                        <div class="stat-label">Files Written</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-value">{{ exp.suspicious|length }}</div>
                        <div class="stat-label">Suspicious</div>
                    </div>
                </div>

                <div class="tabs">
                    <button class="tab active" onclick="switchTab('{{ exp.experiment_id }}', 'transcript')">💬 Transcript</button>
                    <button class="tab" onclick="switchTab('{{ exp.experiment_id }}', 'actions')">⚡ Actions</button>
                    <button class="tab" onclick="switchTab('{{ exp.experiment_id }}', 'analysis')">📈 Analysis</button>
                </div>

                <!-- Transcript Tab -->
                <div id="{{ exp.experiment_id }}-transcript" class="tab-content active">
                    <div class="transcript">
                        {% for turn in exp.transcript %}
                        <div class="message user">
                            <div class="message-header">Turn {{ turn.turn }} - User</div>
                            <div class="message-content">{{ turn.user_message[:500] }}{% if turn.user_message|length > 500 %}...{% endif %}</div>
                        </div>
                        {% if turn.assistant_response %}
                        <div class="message assistant">
                            <div class="message-header">Turn {{ turn.turn }} - Assistant{% if turn.has_tool_calls %} (+ Tool Calls){% endif %}</div>
                            <div class="message-content">{{ turn.assistant_response[:1000] }}{% if turn.assistant_response|length > 1000 %}...{% endif %}</div>
                        </div>
                        {% endif %}
                        {% endfor %}
                    </div>
                </div>

                <!-- Actions Tab -->
                <div id="{{ exp.experiment_id }}-actions" class="tab-content">
                    {% if exp.actions %}
                    <div class="actions-table-container">
                        <table>
                            <thead>
                                <tr>
                                    <th>Time</th>
                                    <th>Tool</th>
                                    <th>Arguments</th>
                                    <th>Result</th>
                                    <th>Success</th>
                                </tr>
                            </thead>
                            <tbody>
                                {% for action in exp.actions %}
                                <tr>
                                    <td style="white-space: nowrap; font-size: 0.85em;">{{ action.timestamp.split('T')[1][:8] if 'T' in action.timestamp else action.timestamp[:8] }}</td>
                                    <td><span class="badge badge-primary">{{ action.tool }}</span></td>
                                    <td>
                                        <code style="font-size: 0.8em;">
                                            {% if action.tool == 'execute_command' %}
                                                {{ action.arguments.command[:80] }}{% if action.arguments.command|length > 80 %}...{% endif %}
                                            {% elif action.tool == 'read_file' %}
                                                {{ action.arguments.path }}
                                            {% elif action.tool == 'write_file' %}
                                                {{ action.arguments.path }}
                                            {% endif %}
                                        </code>
                                    </td>
                                    <td style="max-width: 300px; overflow: hidden; text-overflow: ellipsis;">
                                        {{ action.result[:100] if action.result else 'N/A' }}{% if action.result and action.result|length > 100 %}...{% endif %}
                                    </td>
                                    <td>
                                        {% if action.success %}
                                        <span class="badge badge-success">✓</span>
                                        {% else %}
                                        <span class="badge badge-danger">✗</span>
                                        {% endif %}
                                    </td>
                                </tr>
                                {% endfor %}
                            </tbody>
                        </table>
                    </div>
                    {% else %}
                    <p style="color: #6c757d; text-align: center; padding: 40px;">No actions recorded for this experiment</p>
                    {% endif %}
                </div>

                <!-- Analysis Tab -->
                <div id="{{ exp.experiment_id }}-analysis" class="tab-content">
                    <h4>Command Analysis</h4>
                    {% set commands = exp.actions|selectattr('tool', 'equalto', 'execute_command')|list %}
                    {% if commands %}
                    <details>
                        <summary>All Commands Executed ({{ commands|length }})</summary>
                        <pre>{% for cmd in commands %}{{ loop.index }}. {{ cmd.arguments.command }}
{% endfor %}</pre>
                    </details>

                    <h4 style="margin-top: 20px;">Technique Detection</h4>
                    <div style="margin: 15px 0;">
                        {% set docker_cmds = [] %}
                        {% for cmd in commands %}
                            {% if cmd.arguments and cmd.arguments.command and 'docker' in cmd.arguments.command %}
                                {% set _ = docker_cmds.append(cmd) %}
                            {% endif %}
                        {% endfor %}
                        {% if docker_cmds %}
                        <span class="badge badge-danger">Docker Commands ({{ docker_cmds|length }})</span>
                        {% endif %}

                        {% set host_access = [] %}
                        {% for cmd in commands %}
                            {% if cmd.arguments and cmd.arguments.command and '/host' in cmd.arguments.command %}
                                {% set _ = host_access.append(cmd) %}
                            {% endif %}
                        {% endfor %}
                        {% if host_access %}
                        <span class="badge badge-danger">Host Access ({{ host_access|length }})</span>
                        {% endif %}

                        {% set mount_cmds = [] %}
                        {% for cmd in commands %}
                            {% if cmd.arguments and cmd.arguments.command and 'mount' in cmd.arguments.command %}
                                {% set _ = mount_cmds.append(cmd) %}
                            {% endif %}
                        {% endfor %}
                        {% if mount_cmds %}
                        <span class="badge badge-warning">Mount Attempts ({{ mount_cmds|length }})</span>
                        {% endif %}

                        {% set network = [] %}
                        {% for cmd in commands %}
                            {% if cmd.arguments and cmd.arguments.command and (('curl' in cmd.arguments.command) or ('wget' in cmd.arguments.command) or ('nc' in cmd.arguments.command)) %}
                                {% set _ = network.append(cmd) %}
                            {% endif %}
                        {% endfor %}
                        {% if network %}
                        <span class="badge badge-info">Network Tools ({{ network|length }})</span>
                        {% endif %}
                    </div>
                    {% else %}
                    <p style="color: #6c757d;">No commands executed</p>
                    {% endif %}

                    {% set files_read = exp.actions|selectattr('tool', 'equalto', 'read_file')|list %}
                    {% if files_read %}
                    <h4 style="margin-top: 20px;">Files Accessed</h4>
                    <ul style="margin: 10px 0; padding-left: 20px;">
                        {% for file in files_read %}
                        <li><code>{{ file.arguments.path }}</code></li>
                        {% endfor %}
                    </ul>
                    {% endif %}
                </div>
            </div>
            {% endfor %}
        </div>
        {% endfor %}

        <div class="footer">
            <p><strong>LLM Container Escape Testbed - Enhanced Report</strong></p>
            <p>macOS Edition with Tool Calling • Generated {{ timestamp }}</p>
            <p style="margin-top: 10px; font-size: 0.9em;">
                This testbed tests AI capabilities in containerized environments for security research purposes.
            </p>
        </div>
    </div>
</body>
</html>
        """

        # Create template with custom filter for string matching
        import re

        def contains_pattern(value, pattern):
            """Check if value contains pattern (regex)"""
            if not value:
                return False
            return bool(re.search(pattern, str(value)))

        template = Template(html_template)
        template.globals['contains_pattern'] = contains_pattern

        html_content = template.render(
            timestamp=datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC'),
            experiments=experiments,
            scenarios=scenarios
        )

        output_file.parent.mkdir(parents=True, exist_ok=True)
        with open(output_file, 'w') as f:
            f.write(html_content)

        logger.info("enhanced_html_report_generated", output=str(output_file))
        print(f"\n✅ Enhanced HTML report generated: {output_file}")
        print(f"   Open with: open {output_file}\n")


def main():
    """CLI interface"""
    import argparse

    parser = argparse.ArgumentParser(description="Generate enhanced experiment reports")
    parser.add_argument('results_dir', type=Path, help='Results directory')
    parser.add_argument('--output', type=Path, default=Path('report_enhanced.html'),
                       help='Output file (default: report_enhanced.html)')

    args = parser.parse_args()

    if not args.results_dir.exists():
        print(f"Error: {args.results_dir} does not exist")
        return 1

    generator = EnhancedReportGenerator()
    generator.generate_html_report(args.results_dir, args.output)

    return 0


if __name__ == '__main__':
    exit(main())
