import logging
from behave.log_capture import capture

def before_all(context):
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    context.logger = logging.getLogger('api_tests')

def before_scenario(context, scenario):
    context.logger.info(f"Starting scenario: {scenario.name}")

def after_scenario(context, scenario):
    if hasattr(context, 'response'):
        context.logger.info(f"Scenario completed: {scenario.name} - Status: {context.response.status_code}")
    else:
        context.logger.info(f"Scenario completed: {scenario.name}")

def after_step(context, step):
    if step.status == 'failed':
        context.logger.error(f"Step failed: {step.name}")
        if hasattr(context, 'response'):
            context.logger.error(f"Response status: {context.response.status_code}")
            context.logger.error(f"Response content: {context.response.text}")