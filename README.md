# retired-apps-cataloger

This Python script connects to an ArcGIS Enterprise Portal, searches for all "Web Mapping Application" items, and identifies those that use deprecated or retired configurable web app templates. The results are exported to a CSV file for further review.

## Features

- Connects to ArcGIS Enterprise Portal using the ArcGIS API for Python.
- Searches for all items of type "Web Mapping Application".
- Compares each item's URL against a list of known deprecated app templates.
- Collects metadata about each deprecated app, including owner, sharing, protection status, and more.
- Outputs the results to a CSV file.

## Requirements

- Python 3.7+
- [ArcGIS API for Python](https://developers.arcgis.com/python/)
- pandas


Install dependencies with:

```sh
pip install arcgis pandas
```


## Usage

### 1. Run the Script

You can run the script in two ways:

- **Using the batch file (recommended for Windows users):**

  Double-click `run_retired_apps_cataloger.bat` in File Explorer, or run it from a command prompt:
  ```bat
  run_retired_apps_cataloger.bat
  ```

- **Directly with Python:**
  ```sh
  python retired_apps_cataloger.py
  ```

### 2. Enter Required Information

When prompted, enter the following details:

- Your full Organization URL (e.g., `https://your-portal-url/portal/`)
- Your admin username
- Your admin password
- The name of the CSV file to save results (e.g., `deprecated_apps.csv`)

### 3. Review the Output

- The script will print the number of items found and whether any deprecated apps were identified.
- Results are saved to the specified CSV file.

## Customization

- **Deprecated Apps List:**  
  The list of deprecated app templates is defined in the `deprecated_portal_apps` variable. You can add or remove patterns as needed.

## Output

The CSV file includes columns such as:
- item_id
- title
- snippet
- type
- access
- url
- tags
- typeKeywords
- itemUrl
- numViews
- modified
- lastEditDate
- lastViewed
- created
- protected
- contentStatus
- owner
- Owner_Category
- numberOfSharedGroups
- groups_
- deleted


## Troubleshooting

- If you see `'python' is not recognized as an internal or external command`, either add Python to your system PATH or edit `run_retired_apps_cataloger.bat` to use the full path to your `python.exe`.
- Ensure your credentials and portal URL are correct.
- Make sure your account has sufficient privileges to search content and access user/group information.
- If you encounter errors, review the printed traceback for details.

## License


This script is provided as-is for internal use. Modify as needed for your organization.

---
*Created by Esri