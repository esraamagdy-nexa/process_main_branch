# Nexa Recruitment Survey Module

This module provides enhanced integration between the Recruitment and Survey modules in Odoo, allowing surveys to be linked to recruitment stages and automatically displaying applicant information during survey completion.

## Features

### 1. Survey Selection in Application Stages
- Add a survey selection field to application stages
- Only recruitment-type surveys can be selected
- Link specific surveys to specific recruitment stages

### 2. Smart Buttons in Applications
- **Interview Results Button**: Shows completed surveys count and opens survey results for the applicant
- **Start Survey Button**: Shows when the current stage has a survey configured and starts the linked survey with applicant context
- **All Surveys Button**: Opens all survey results for debugging purposes

### 3. Enhanced Survey Integration
- **Applicant Context**: Automatically passes applicant information to surveys when started from application form
- **Survey Linking**: Completed surveys are properly linked to applicants
- **Real-time Updates**: Survey completion count updates automatically
- **Notifications**: Applicants receive notifications when surveys are completed
- **Access Error Fix**: Resolves survey access errors by using proper URL parameters instead of pre-creating user inputs

### 4. Application Info Display in Surveys
- Display application information at the start of recruitment surveys
- Shows applicant name, contact info, job position, current stage, and company
- Information is automatically populated from the application context
- Improved template with better error handling and responsive design

## Installation

1. Install the module in your Odoo instance
2. Update the module list
3. Install the "Nexa Recruitment Survey" module

## Usage

### Setting Up Survey for a Stage

1. Go to Recruitment > Configuration > Stages
2. Edit a stage (e.g., "Interview" stage)
3. In the "Survey Settings" section, select a recruitment survey
4. Save the stage

### Using the Smart Buttons

1. Go to Recruitment > Applications
2. Open an application
3. You will see three smart buttons:
   - **Interview Results**: Shows completed surveys count and opens survey results for this applicant
   - **Start Survey**: Only visible when the current stage has a survey configured, starts the survey with applicant info
   - **All Surveys**: Opens all survey results for debugging purposes

### Survey Display

When a recruitment survey starts, it will automatically display:
- Applicant name
- Contact information (email, phone)
- Applied job position
- Current recruitment stage

## Technical Details

### Models

- `hr.recruitment.stage`: Extended with survey selection field
- `hr.applicant`: Extended with smart button actions and survey count computation
- `survey.user_input`: Extended with applicant linking and completion notifications

### Key Fields

#### Stage Model
- `recruitment_survey_id`: Many2one field linking to recruitment surveys

#### Application Model
- `stage_survey_id`: Related field to get the survey from current stage
- `completed_surveys_count`: Computed field showing number of completed surveys
- `action_view_stage_survey()`: Opens survey results for this applicant
- `action_start_stage_survey()`: Starts survey with applicant context
- `action_view_all_surveys()`: Opens all survey results for debugging

#### Survey User Input Model
- `applicant_id`: Many2one field linking to the applicant
- `_mark_done()`: Override to handle applicant notifications and count updates

### Controllers

- `ApplicantSurvey`: Overrides survey controller to handle applicant context in recruitment surveys
- `_prepare_survey_data()`: Adds applicant context to survey data
- `_prepare_retry_additional_values()`: Maintains applicant context when retrying surveys

### Templates

- Inherits `survey.survey_fill_header` to add application information at survey start
- Improved template with better error handling and responsive layout
- Uses applicant_context data from controller for reliable information display

## Dependencies

- `base`
- `hr_recruitment`
- `survey`
- `hr`

## License

LGPL-3

## Troubleshooting

### Survey Access Error

If you get a "Survey Access Error" when starting a survey, check the following:

1. **Survey Configuration**:
   - Ensure the survey is active
   - Check that the survey type is set to "Recruitment"
   - Verify the survey has an access token

2. **Survey Access Mode**:
   - For public access, set Access Mode to "Anyone with the link"
   - For restricted access, ensure proper authentication is configured

3. **Stage Configuration**:
   - Verify that the recruitment stage has a survey selected
   - Check that the selected survey is of type "Recruitment"

4. **Debugging**:
   - Check the Odoo logs for any error messages
   - Use the test script provided to verify functionality
   - Ensure the survey has questions configured

## Support

For support and questions, please contact the development team.
