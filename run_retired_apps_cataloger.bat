REM ------------------------------------------------------------------------------
REM Copyright 2025 Esri
REM Licensed under the Apache License, Version 2.0 (the "License");
REM you may not use this file except in compliance with the License.
REM You may obtain a copy of the License at
REM
REM   http://www.apache.org/licenses/LICENSE-2.0
REM
REM Unless required by applicable law or agreed to in writing, software
REM distributed under the License is distributed on an "AS IS" BASIS,
REM WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
REM See the License for the specific language governing permissions and
REM limitations under the License.
REM ------------------------------------------------------------------------------
REM Name: retired_apps_cataloger.bat
REM Description: Catalogs deprecated Configurable Web Apps and AppBuilder Extensions in an ArcGIS Enterprise Portal.
REM Version: 20251031
REM Requirements: ArcGIS Enterprise 11.0+ with ArcGIS API for Python installed
REM Required Arguments: Organization URL, Admin Username, Admin Password
REM Usage: python.exe retired_apps_cataloger.py -c:<Optional:command(s)> -i:<config_file>
REM Notes: Type 'python.exe retired_apps_cataloger.py' to display the usage and a list of valid command codes.
REM Author: Esri
REM ------------------------------------------------------------------------------

@echo off
REM Batch file to run retired_apps_cataloger.py
python retired_apps_cataloger.py
pause
