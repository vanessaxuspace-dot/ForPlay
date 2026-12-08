# ForPlay

ForPlay is a Chinese-language activity picker. Choose a category and draw a play idea with a short description, estimated duration, and materials. Ideas do not repeat until the selected category's draw pile is used.

## Run locally

Create and activate a Python virtual environment, install the packages listed in requirements.txt, then start the Flask development server:

    flask --app app run

Open http://127.0.0.1:5000.

## Routes

- / serves the activity picker.
- /api/ideas returns all ideas as JSON. Add ?category=indoor, ?category=outdoor, ?category=creative, or ?category=group to filter.
- /healthz returns a health-check response.

The Azure workflow expects an Azure Web App name and the AZURE_WEBAPP_PUBLISH_PROFILE repository secret. Configure those before enabling deployment from the main branch.
