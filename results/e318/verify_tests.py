"""Coverage for the CPU library only. Keep raw host metadata in temporary storage."""

from common18 import *
import subprocess, tempfile, xml.etree.ElementTree as ET, collections, resource


def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        env = dict(
            os.environ,
            COVERAGE_FILE=str(root / ".coverage"),
            PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
        )
        subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                "-q",
                "tests",
                "-p",
                "pytest_cov.plugin",
                "--cov=.",
                "--cov-branch",
                "--cov-report=json:" + str(root / "cov.json"),
                "--junitxml=" + str(root / "test.xml"),
            ],
            check=True,
            cwd=D,
            env=env,
        )
        x = ET.parse(root / "test.xml").getroot()[0]
        groups = collections.Counter(v.get("classname").split(".")[-1] for v in x)
        require(all(x.get(k) == "0" for k in ["errors", "failures", "skipped"]))
        table(
            "tests",
            [
                dict(group=k, passed=v, failed=0, skipped=0)
                for k, v in sorted(groups.items())
            ],
        )
        metrics = json.loads((root / "cov.json").read_text())["files"]
        names = "common18 tokenizer_audit raw_logits binary_scoring label_bias numerical_validation secure_storage checkpoint_manager recovery budget_controller pilot_gate dry_run cost_estimator".split()
        total = collections.Counter()
        for k in names:
            total.update(metrics[k + ".py"]["summary"])
        dump(
            "reports/test_summary.json",
            dict(
                passed=int(x.get("tests")),
                seconds=float(x.get("time")),
                failed=0,
                skipped=0,
                peak_RSS_KiB=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
                modules=names,
                lines=[total["covered_lines"], total["num_statements"]],
                branches=[total["covered_branches"], total["num_branches"]],
            ),
        )


if __name__ == "__main__":
    main()
