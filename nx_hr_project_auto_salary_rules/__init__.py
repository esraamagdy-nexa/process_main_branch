from . import models
import logging

_logger = logging.getLogger(__name__)

# Create salary rules for existing projects after module installation
def post_init_hook(env):
    Project = env['project.project']
    Company = env['res.company']

    companies = Company.search([])

    total_created = 0
    total_skipped = 0

    for company in companies:
        Project_company = Project.with_company(company)

        projects = Project_company.search([
            ('salary_rule_id', '=', False),
            '|',
            ('company_id', '=', company.id),
            ('company_id', '=', False),
        ])

        if not projects:
            continue

        if not company.project_salary_rule_code:
            _logger.warning(
                "No salary rule template configured for company '%s'. Skipped %s projects.",company.name,len(projects))
            total_skipped += len(projects)
            continue

        for project in projects:
            try:
                project._create_salary_rule()
                total_created += 1
            except Exception as e:
                _logger.error("Failed to create salary rule for project '%s': %s",project.name,e)
                total_skipped += 1

    if total_created or total_skipped:
        _logger.info("Salary rules created for %s projects, %s skipped",total_created,total_skipped)