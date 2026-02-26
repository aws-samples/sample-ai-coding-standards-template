"""
CDK app for the helloworldcognito application.
"""

import os

import aws_cdk as cdk
from config import STACK_PREFIX
from stacks.user_auth_status_stack import UserAuthStatusStack

app = cdk.App()

# Get account and region from environment or AWS context
# Priority: CDK_DEPLOY_* > CDK_DEFAULT_* > AWS SDK defaults
account = (
    os.environ.get("CDK_DEPLOY_ACCOUNT")
    or os.environ.get("CDK_DEFAULT_ACCOUNT")
    or os.environ.get("AWS_ACCOUNT_ID")
)
region = (
    os.environ.get("CDK_DEPLOY_REGION")
    or os.environ.get("CDK_DEFAULT_REGION")
    or os.environ.get("AWS_REGION")
    or os.environ.get("AWS_DEFAULT_REGION")
)

env = cdk.Environment(
    account=account,
    region=region,
)

user_auth_status_stack = UserAuthStatusStack(
    app, f"{STACK_PREFIX}-UserAuthStatusStack", env=env
)

# Add Project tag to all resources in the stack
cdk.Tags.of(user_auth_status_stack).add("Project", "{{ cookiecutter.project_slug }}")  # fmt: skip

app.synth()
