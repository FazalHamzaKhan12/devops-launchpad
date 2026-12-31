"""HTTP routes for DevOps Launchpad."""

from flask import Blueprint, Response, current_app, jsonify, render_template

main_bp = Blueprint("main", __name__)

DEVOPS_TECHNOLOGIES = [
    {
        "name": "Linux",
        "category": "Operating System",
        "icon": "bi-terminal-fill",
        "description": (
            "Server administration, shell scripting, systemd services, file permissions, "
            "and Ubuntu EC2 operations."
        ),
    },
    {
        "name": "Git and GitHub",
        "category": "Version Control",
        "icon": "bi-git",
        "description": (
            "Branching workflows, pull requests, code reviews, release tagging, "
            "and package hosting with GHCR."
        ),
    },
    {
        "name": "Docker",
        "category": "Containerization",
        "icon": "bi-box-seam-fill",
        "description": (
            "Reproducible multi-stage images, non-root containers, health checks, "
            "and Docker Compose orchestration."
        ),
    },
    {
        "name": "GitHub Actions",
        "category": "Automation",
        "icon": "bi-lightning-charge-fill",
        "description": (
            "Automated testing, linting, container image builds, and continuous "
            "deployment pipelines."
        ),
    },
    {
        "name": "AWS",
        "category": "Cloud Platform",
        "icon": "bi-cloud-fill",
        "description": (
            "EC2 compute instances, security groups, networking basics, and reliable "
            "cloud hosting."
        ),
    },
    {
        "name": "Kubernetes",
        "category": "Orchestration",
        "icon": "bi-diagram-3-fill",
        "description": (
            "Declarative workloads, rolling updates, self-healing pods, and scalable "
            "container clusters."
        ),
    },
    {
        "name": "CI/CD",
        "category": "Delivery Practices",
        "icon": "bi-arrow-repeat",
        "description": (
            "Fast feedback loops, automated quality gates, immutable artifacts, "
            "and repeatable zero-surprise releases."
        ),
    },
]


def _get_deployment_info() -> dict[str, str]:
    """Build deployment metadata dictionary from application configuration."""
    return {
        "app_name": current_app.config["APP_NAME"],
        "app_version": current_app.config["APP_VERSION"],
        "environment": current_app.config["APP_ENV"],
        "deployment_status": current_app.config["DEPLOYMENT_STATUS"],
        "health": "Healthy",
    }


@main_bp.route("/")
def home() -> str:
    """Render the DevOps Launchpad home page."""
    return render_template(
        "index.html",
        technologies=DEVOPS_TECHNOLOGIES,
        deployment=_get_deployment_info(),
    )


@main_bp.route("/about")
def about() -> str:
    """Render the About page explaining project purpose and learning goals."""
    return render_template(
        "about.html",
        deployment=_get_deployment_info(),
    )


@main_bp.route("/health")
def health() -> tuple[Response, int]:
    """Return JSON health status for Docker health checks and deployment verification."""
    payload = {
        "status": "healthy",
        "app": current_app.config["APP_NAME"],
        "version": current_app.config["APP_VERSION"],
        "environment": current_app.config["APP_ENV"],
        "deployment_status": current_app.config["DEPLOYMENT_STATUS"],
    }
    return jsonify(payload), 200
