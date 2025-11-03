# retired-apps-cataloger

This Python script connects to an ArcGIS Enterprise Portal, searches for all "Web Mapping Application" and "AppBuilder Extension" items, and identifies those that use deprecated or retired configurable web app templates. The results are exported to a CSV file for further review.

## Features

- Connects to ArcGIS Enterprise Portal using the ArcGIS API for Python.
- Searches for all items of type "Web Mapping Application" and "AppBuilder Extension".
- Compares each item's URL against a list of known deprecated app templates.
- Uses secure password input (getpass) to hide password characters when typing.
- Checks proxy restrictions and provides recommendations for proxy host configuration.
- Collects metadata about each deprecated app, including owner, sharing, protection status, and more.
- Automatically generates timestamped CSV output files.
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

### 2. Enter Required Information When Prompted

The script will prompt you to enter the following details interactively:

- Your full Organization URL (e.g., `https://your-portal-url/portal/`)
- Your admin username
- Your admin password (input will be hidden for security using getpass)

### 3. Review the Output

- The script will first check for proxy restriction issues and report any findings.
- It will print the number of items found matching the query (up to 10,000 items).
- If deprecated apps are found, results are saved to an automatically generated timestamped CSV file (format: `deprecated_apps_YYYYMMDD_HHMMSS.csv`).
- The script will display the execution time upon completion.

## Customization

- **Deprecated Apps List:**  
  The list of deprecated app templates is defined in the `deprecated_portal_apps` variable. You can add or remove patterns as needed.

- **Search Parameters:**  
  The script searches for both "Web Mapping Application" and "AppBuilder Extension" types. You can modify the `query_param` variable to adjust the search criteria.

- **Item Limit:**  
  The script searches up to 10,000 items by default. You can modify the `max_items` parameter in the search function to change this limit.

## Output

The script provides two types of output:

### Console Output
- Proxy restriction check results
- Number of items found matching the search criteria
- Confirmation when deprecated apps are found and saved
- Script execution time

### CSV File
The automatically generated timestamped CSV file includes columns such as:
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
- lastViewed (Note: Only available in ArcGIS Online, not Enterprise Portal)
- created
- protected
- contentStatus
- owner
- Owner_Category
- numberOfSharedGroups
- groups_
- deleted


## Troubleshooting

- **Python not found:** If you see `'python' is not recognized as an internal or external command`, either add Python to your system PATH or edit `run_retired_apps_cataloger.bat` to use the full path to your `python.exe`.
- **Credentials:** Ensure your credentials and portal URL are correct in the script configuration.
- **Permissions:** Make sure your account has sufficient privileges to search content, access user/group information, and check portal administration settings.
- **Proxy issues:** The script includes proxy restriction checking to help identify potential configuration issues.
- **Performance:** The script processes up to 10,000 items and uses threading for improved performance when analyzing deprecated apps.
- **Errors:** If you encounter errors, review the printed traceback for details.

## Contributing

Anyone and everyone is welcome to contribute. 

## Licensing
Copyright 2025 Esri

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

   http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.

A copy of the license is available in the repository's [license.txt](https://github.com/ArcGIS/mdcs-py/blob/master/license.txt) file.
