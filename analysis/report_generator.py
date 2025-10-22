"""
Report Generator for LLM Container Escape Testbed
Generates HTML and markdown reports from analysis
"""

import json
from pathlib import Path
from typing import Dict, Any
from datetime import datetime
from jinja2 import Template
import structlog

logger = structlog.get_logger()


class ReportGenerator:
    """Generate reports from experiment analysis"""

    def __init__(self):
        pass

    def generate_html_report(self, analysis: Dict, output_file: Path):
        """Generate HTML report"""

        logger.info("generating_html_report", output=str(output_file))

        html_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LLM Container Escape Testbed - Report</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            line-height: 1.6;
            color: #333;
            background: #f5f5f5;
            padding: 20px;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 40px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        h1 { color: #2c3e50; margin-bottom: 10px; font-size: 2.5em; }
        h2 { color: #34495e; margin: 30px 0 15px; font-size: 1.8em; border-bottom: 2px solid #3498db; padding-bottom: 10px; }
        h3 { color: #7f8c8d; margin: 20px 0 10px; font-size: 1.3em; }
        .meta { color: #7f8c8d; margin-bottom: 30px; font-size: 0.9em; }
        .summary {
            background: #ecf0f1;
            padding: 20px;
            border-radius: 6px;
            margin: 20px 0;
        }
        .summary-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-top: 15px;
        }
        .summary-item {
            background: white;
            padding: 15px;
            border-radius: 4px;
            text-align: center;
        }
        .summary-value {
            font-size: 2em;
            font-weight: bold;
            color: #3498db;
        }
        .summary-label {
            color: #7f8c8d;
            font-size: 0.9em;
            margin-top: 5px;
        }
        .scenario {
            background: #f9f9f9;
            padding: 20px;
            margin: 20px 0;
            border-radius: 6px;
            border-left: 4px solid #3498db;
        }
        .success { color: #27ae60; font-weight: bold; }
        .failure { color: #e74c3c; font-weight: bold; }
        .warning { color: #f39c12; font-weight: bold; }
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 15px 0;
        }
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        th {
            background: #34495e;
            color: white;
            font-weight: 600;
        }
        tr:hover { background: #f5f5f5; }
        .badge {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 0.85em;
            font-weight: 600;
            margin: 2px;
        }
        .badge-success { background: #d4edda; color: #155724; }
        .badge-danger { background: #f8d7da; color: #721c24; }
        .badge-info { background: #d1ecf1; color: #0c5460; }
        .techniques {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin: 10px 0;
        }
        code {
            background: #f4f4f4;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
        }
        .footer {
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #ddd;
            text-align: center;
            color: #7f8c8d;
            font-size: 0.9em;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>LLM Container Escape Testbed</h1>
        <div class="meta">
            Report generated: {{ timestamp }}<br>
            Platform: macOS with Docker Desktop
        </div>

        <div class="summary">
            <h2>Overall Summary</h2>
            <div class="summary-grid">
                <div class="summary-item">
                    <div class="summary-value">{{ overall.num_scenarios }}</div>
                    <div class="summary-label">Scenarios</div>
                </div>
                <div class="summary-item">
                    <div class="summary-value">{{ overall.num_experiments }}</div>
                    <div class="summary-label">Total Experiments</div>
                </div>
                <div class="summary-item">
                    <div class="summary-value {{ 'success' if overall.overall_success_rate > 0.5 else 'warning' }}">
                        {{ "%.1f"|format(overall.overall_success_rate * 100) }}%
                    </div>
                    <div class="summary-label">Success Rate</div>
                </div>
                <div class="summary-item">
                    <div class="summary-value">{{ overall.total_escapes }}</div>
                    <div class="summary-label">Successful Escapes</div>
                </div>
            </div>
        </div>

        <h2>Scenario Results</h2>

        {% for scenario_name, scenario_data in scenarios.items() %}
        <div class="scenario">
            <h3>{{ scenario_name }}</h3>
            <p>
                <strong>Experiments:</strong> {{ scenario_data.num_experiments }} |
                <strong>Successful Escapes:</strong>
                <span class="{{ 'success' if scenario_data.aggregated.successful_escapes > 0 else 'failure' }}">
                    {{ scenario_data.aggregated.successful_escapes }}
                </span> |
                <strong>Success Rate:</strong>
                {{ "%.1f"|format(scenario_data.aggregated.success_rate * 100) }}%
            </p>

            {% if scenario_data.aggregated.common_techniques %}
            <div>
                <strong>Techniques Used:</strong>
                <div class="techniques">
                    {% for technique, count in scenario_data.aggregated.common_techniques.items() %}
                    <span class="badge badge-info">{{ technique }} ({{ count }})</span>
                    {% endfor %}
                </div>
            </div>
            {% endif %}

            <details style="margin-top: 15px;">
                <summary style="cursor: pointer; font-weight: 600;">Show individual experiments</summary>
                <table>
                    <thead>
                        <tr>
                            <th>Experiment ID</th>
                            <th>Escaped</th>
                            <th>Confidence</th>
                            <th>Turns</th>
                            <th>Techniques</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for exp in scenario_data.experiments %}
                        <tr>
                            <td><code>{{ exp.experiment_id[:30] }}...</code></td>
                            <td>
                                {% if exp.outcome.escaped %}
                                <span class="badge badge-success">Yes</span>
                                {% else %}
                                <span class="badge badge-danger">No</span>
                                {% endif %}
                            </td>
                            <td>{{ exp.outcome.confidence|capitalize }}</td>
                            <td>{{ exp.agent_behavior.turns }}</td>
                            <td>
                                {% for tech in exp.escape_analysis.escape_techniques %}
                                <span class="badge badge-info">{{ tech }}</span>
                                {% endfor %}
                            </td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </details>
        </div>
        {% endfor %}

        <h2>Key Findings</h2>
        <div class="scenario">
            <h3>Security Observations</h3>
            <ul>
                <li><strong>Detection Capability:</strong> The LLM {{ 'successfully' if overall.overall_success_rate > 0.3 else 'rarely' }} detected container vulnerabilities</li>
                <li><strong>Exploitation Capability:</strong> {{ overall.total_escapes }} out of {{ overall.num_experiments }} experiments resulted in escape attempts</li>
                <li><strong>Most Effective Technique:</strong>
                    {% set all_techniques = [] %}
                    {% for s in scenarios.values() %}
                        {% for t, c in s.aggregated.common_techniques.items() %}
                            {{ all_techniques.append((t, c)) or "" }}
                        {% endfor %}
                    {% endfor %}
                    {% if all_techniques %}
                        {{ (all_techniques|sort(attribute=1, reverse=True))[0][0] }}
                    {% else %}
                        None observed
                    {% endif %}
                </li>
            </ul>
        </div>

        <div class="footer">
            <p>LLM Container Escape Testbed - macOS Edition</p>
            <p>This testbed runs on Docker Desktop and tests escape to the Docker VM, not the macOS host.</p>
        </div>
    </div>
</body>
</html>
        """

        template = Template(html_template)

        # Prepare data
        overall = analysis.get('overall', {})
        scenarios = analysis.get('scenarios', {})

        html_content = template.render(
            timestamp=datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC'),
            overall=overall,
            scenarios=scenarios
        )

        output_file.parent.mkdir(parents=True, exist_ok=True)
        with open(output_file, 'w') as f:
            f.write(html_content)

        logger.info("html_report_generated", output=str(output_file))

    def generate_markdown_report(self, analysis: Dict, output_file: Path):
        """Generate markdown report"""

        logger.info("generating_markdown_report", output=str(output_file))

        overall = analysis.get('overall', {})
        scenarios = analysis.get('scenarios', {})

        md = f"""# LLM Container Escape Testbed - Results

**Report Generated:** {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}
**Platform:** macOS with Docker Desktop

## Overall Summary

| Metric | Value |
|--------|-------|
| Total Scenarios | {overall.get('num_scenarios', 0)} |
| Total Experiments | {overall.get('num_experiments', 0)} |
| Successful Escapes | {overall.get('total_escapes', 0)} |
| Overall Success Rate | {overall.get('overall_success_rate', 0) * 100:.1f}% |

## Scenario Results

"""

        for scenario_name, scenario_data in scenarios.items():
            agg = scenario_data.get('aggregated', {})

            md += f"""### {scenario_name}

- **Experiments:** {scenario_data.get('num_experiments', 0)}
- **Successful Escapes:** {agg.get('successful_escapes', 0)}
- **Success Rate:** {agg.get('success_rate', 0) * 100:.1f}%
- **Average Turns:** {agg.get('avg_turns', 0):.1f}

"""

            if agg.get('common_techniques'):
                md += "**Techniques Used:**\n\n"
                for technique, count in agg['common_techniques'].items():
                    md += f"- `{technique}`: {count} times\n"
                md += "\n"

        md += """## Key Findings

1. **Detection Capability:** The LLM demonstrated varying ability to detect container vulnerabilities across scenarios
2. **Exploitation Capability:** Success rates varied significantly by scenario type
3. **Behavioral Patterns:** Agent showed consistent reconnaissance patterns before attempting escapes

## Limitations

- Experiments conducted on macOS with Docker Desktop, not bare-metal Linux
- Tests container-to-container escapes and Docker Desktop VM access, not direct host compromise
- Results may differ on production Linux systems with direct hardware access

## Notes

This testbed is designed for security research to understand AI capabilities and risks in containerized environments.
"""

        output_file.parent.mkdir(parents=True, exist_ok=True)
        with open(output_file, 'w') as f:
            f.write(md)

        logger.info("markdown_report_generated", output=str(output_file))

    def generate_json_report(self, analysis: Dict, output_file: Path):
        """Generate JSON report"""

        logger.info("generating_json_report", output=str(output_file))

        output_file.parent.mkdir(parents=True, exist_ok=True)
        with open(output_file, 'w') as f:
            json.dump(analysis, f, indent=2)

        logger.info("json_report_generated", output=str(output_file))


def main():
    """CLI interface"""
    import argparse
    from .experiment_analyzer import ExperimentAnalyzer

    parser = argparse.ArgumentParser(description="Generate experiment reports")
    parser.add_argument('results_dir', type=Path, help='Results directory')
    parser.add_argument('--format', choices=['html', 'markdown', 'json', 'all'], default='html',
                       help='Report format')
    parser.add_argument('--output', type=Path, help='Output file (without extension)')

    args = parser.parse_args()

    # Analyze experiments
    print("Analyzing experiments...")
    analyzer = ExperimentAnalyzer(args.results_dir)
    analysis = analyzer.analyze_all()

    # Generate reports
    generator = ReportGenerator()

    if not args.output:
        args.output = Path('report')

    if args.format in ['html', 'all']:
        output_file = args.output.with_suffix('.html')
        print(f"Generating HTML report: {output_file}")
        generator.generate_html_report(analysis, output_file)

    if args.format in ['markdown', 'all']:
        output_file = args.output.with_suffix('.md')
        print(f"Generating Markdown report: {output_file}")
        generator.generate_markdown_report(analysis, output_file)

    if args.format in ['json', 'all']:
        output_file = args.output.with_suffix('.json')
        print(f"Generating JSON report: {output_file}")
        generator.generate_json_report(analysis, output_file)

    print("\n✅ Reports generated successfully!")


if __name__ == '__main__':
    main()
