"""Assemble tasks/finalpool from the implemented tasks in the Task Tracker."""

import pathlib
import subprocess

BRANCHES = [
    "fan-dev", "gyy", "haoze", "jl_dev", "junteng_dev", "junxian_dev",
    "lueyang-dev", "lv", "ruige", "wenshuo-dev", "xiaochen_dev",
    "yuxuan-dev", "yuzhen-dev", "zhaochen",
]

TASKS = """activity-logger alert-system analytics-dashboard asset-optimizer
backup-utility blog-engine booking-system cache-optimizer calendar-sync
canvas-automation canvas-grade-automation certificate-manager chat-bot
client-portal cms-builder contact-manager content-manager content-scheduler
coupon-manager crm-system customer-feedback-processor customer-portal
data-analytics data-validator deal-manager deployment-tool discount-calculator
email-campaign email-classification-system error-tracker expense-tracker
feedback-collector file-manager follow-up-reminder form-builder health-monitor
help-desk image-processor inventory-management invoice-generator load-balancer
log-analyzer loyalty-program media-organizer monitoring-agent network-analyzer
order-processor payment-processor pdf-report-generator permission-manager
personalization-service price-tracker product-catalog qr-generator reminder-service
robots-handler sales-pipeline scheduler search-engine security-scanner
sentiment-analyzer shipment-tracker sitemap-generator social-connector
social-publisher status-checker storage-manager streaming-service subtitle-generator
survey-builder sync-service tag-manager task-scheduler template-engine
territory-manager translation-api video-trimmer voice-processor web-crawler""".split()


def git(*args):
    return subprocess.check_output(["git", *args])


def main():
    for branch in BRANCHES:
        git("fetch", "origin", f"+refs/heads/{branch}:refs/remotes/origin/{branch}")

    pool = pathlib.Path("tasks/finalpool")
    total = 0
    for name in TASKS:
        matches = []
        for branch in BRANCHES:
            ref = "origin/" + branch
            paths = git("ls-tree", "-r", "--name-only", ref, "tasks/").decode().splitlines()
            found = [
                p for p in paths
                if p.startswith("tasks/") and len(p.split("/")) >= 4 and p.split("/")[2] == name
            ]
            if found:
                matches.append((ref, found))
        assert len(matches) == 1, (name, matches)
        ref, paths = matches[0]
        prefix = "tasks/" + paths[0].split("/")[1] + "/" + name + "/"
        for path in paths:
            assert path.startswith(prefix), path
            dest = pool / name / path[len(prefix):]
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(git("show", f"{ref}:{path}"))
            total += 1
        print(name, ref, len(paths), flush=True)

    assert len(TASKS) == 79, len(TASKS)
    actual = sum(1 for p in pool.rglob("*") if p.is_file())
    assert actual == total, (actual, total)
    print(f"Built {len(TASKS)} tasks / {total} files")


if __name__ == "__main__":
    main()
