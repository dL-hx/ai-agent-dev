from __future__ import annotations

from pathlib import Path

from storage import save_report
from workflow import ReportWorkflow


def main():
    workflow = ReportWorkflow(max_retry=1)
    result = workflow.run("写一份Agent工作流设计报告")

    output_path = save_report(
        result,
        output_dir=Path(__file__).resolve().parents[3] / "output",
        prefix="study_plan",  # 可改成 report / agent_report
    )

    print("最终输出:\n")
    print(result["draft"])
    print(f"\n已保存到: {output_path}")


if __name__ == "__main__":
    main()