# ------------------------------------------------------------------------------
# Copyright 2025 Esri
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
# ------------------------------------------------------------------------------
# Name: retired_apps_cataloger.py
# Description: Catalogs deprecated Configurable Web Apps and AppBuilder Extensions in an ArcGIS Enterprise Portal.
# Version: 20251031
# Requirements: ArcGIS Enterprise 11.0+ with ArcGIS API for Python installed
# Required Arguments: Organization URL, Admin Username, Admin Password
# Usage: python.exe retired_apps_cataloger.py -c:<Optional:command(s)> -i:<config_file>
# Notes:Type 'python.exe retired_apps_cataloger.py' to display the usage and a list of valid command codes.
# Author: Esri 
# ------------------------------------------------------------------------------
#!/usr/bin/env python

from arcgis.gis import GIS
import traceback
import time
import pandas as pd
from datetime import datetime
import getpass
import json

# Define variables for GIS Connection, query parameters, CSV file, and owner lookup
ORG_URL = input("Enter your full Organization URL: ")
USERNAME = input("Enter your admin username: ")
#In the batch file, obscure the password input for security
PASSWORD = getpass.getpass("Enter your admin password: ")
QUERY_PARAM = 'type:"Web Mapping Application" OR type:"AppBuilder Extension"'
CSV_TABLE = f"deprecated_apps_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
OWNER_LOOKUP = {}

# Define the list of deprecated Configurable Web Apps and other url patterns
deprecated_portal_apps = [
    "apps/webappviewer/index.html",
    "apps/webappviewer3d/index.html",
    "apps/3DViz/index.html",
    "apps/AttachmentViewer/index.html",
    "apps/FilterGallery/index.html",
    "apps/CompareAnalysis/index.html",
    "apps/Compare3d/index.html",
    "apps/Directions/index.html",
    "apps/Editor/index.html",
    "apps/Profile/index.html",
    "apps/InteractiveFilter/index.html",
    "apps/ImageInterpretation/index.html",
    "apps/ImageryViewer/index.html",
    "apps/ImpactSummary/index.html",
    "apps/InformationLookup/index.html",
    "apps/InteractiveLegend/index.html",
    "apps/LayerShowcase/index.html",
    "apps/LocalPerspective/index.html",
    "apps/MapCarousel/index.html",
    "apps/MapsAndAppsGallery/index.html",
    "apps/Styler/index.html",
    "apps/MapTools/index.html",
    "apps/MapAndAppGallery/index.html",
    "apps/Media/index.html",
    "apps/MinimalGallery/index.html",
    "apps/Minimalist/index.html",
    "apps/PublicGallery/index.html",
    "apps/PublicInformation/index.html",
    "apps/3DInsetMap/index.html",
    "apps/SimpleViewer/index.html",
    "apps/3DScene/index.html",
    "apps/StoryMapBasic/index.html",
    "apps/Cascade/index.html",
    "apps/MapJournal/index.html",
    "apps/MapSeries/index.html",
    "apps/MapShortlist/index.html",
    "apps/StorytellingSwipe/index.html",
    "apps/MapTour/index.html",
    "apps/SummaryViewer/index.html",
    "apps/TimeAware/index.html",
    "apps/ZoneLookup/index.html",
    "apps/Viewer/index.html",
    "apps/Solutions/s2.html?appid=",
    "apps/GeoList/index.html",
    "apps/Elevations/index.html",
    "apps/View/index.html",
    "apps/Compare/index.html",
    "apps/CrowdsourceManager/index.html",
    "apps/CrowdsourcePolling/index.html",
    "apps/CrowdsourceReporter/index.html",
    "apps/GeoForm/index.html",
    "apps/ImageMask/index.html",
    "apps/ImageVisit/index.html",
    "apps/Viewer/index.html"
]

def array_to_string(array):

    """
    Convert an array to a comma-separated string.
    
    Variables: array (list of items)
    
    Returns: Comma-separated string of items in the array
    """

    return ", ".join([str(x) for x in array])

def get_is_protected(item):

    """
    Check if the item is delete-protected.
    
    Variables: item (item object)
    
    Returns: 1 if protected, 0 otherwise
    """

    try:
        if item.protect:
            return 1
        else:
            return 0
    except Exception as error:
        print(f"\tIssue checking if item is protected: {item.title}\nError: {error}")
        return 0

def build_item_Url(itemId):
    """
    Build the URL for the item in the Enterprise Portal.
    
    Variables: itemId (ID of the item)
    
    Returns: URL string for the item
    """

    return f"{ORG_URL}/home/item.html?id={itemId}"

def get_shared_groups(item):

    """
    Get the number of groups the item is shared with and their titles.

    Variables: item (item object)
    
    Returns: Tuple containing the number of shared groups and a string of their titles
    """
    try:
        if item.sharing.groups.list():
            shared_groups = item.sharing.groups.list()
            if len(shared_groups) > 0:
                shared_group_titles = [group["title"] for group in shared_groups]
                return len(shared_groups), "; ".join(shared_group_titles)
            else:
                return 0, ""
        else:
            return 0, ""
    except Exception as error:
        print(f"\tIssue checking shared users: {item.title}\nError: {error}")
        return 0, ""

def get_owner_categories(owner, gis):

    """
    Get the categories of the owner of the item.
    
    Variables: owner (username of the item owner), gis (GIS object)
    
    Returns: Comma-separated string of categories or an empty string if none
    """

    if owner in OWNER_LOOKUP:
        return OWNER_LOOKUP[owner]
    else:
        try:
            user = gis.users.get(owner)
            if user is not None:
                categories = user.categories
                if categories is not None and len(categories) > 0:
                    str_categories = array_to_string(categories)
                    OWNER_LOOKUP[owner] = str_categories
                    return str_categories
                else:
                    return ""
            else:
                return ""
        except Exception as error:
            print(f"\tIssue checking owner categories: {owner}\nError: {error}")
            return ""

def convert_epoch_to_datetime(epoch_time):
    """
    Convert epoch time to a human-readable datetime string.

    Variables: epoch_time (epoch time in milliseconds)
    
    Returns: Datetime string in the format 'YYYY-MM-DD HH:MM:SS'
    """
    if epoch_time is not None:
        return pd.to_datetime(epoch_time, unit='ms').strftime('%Y-%m-%d %H:%M:%S')
    else:
        return ""
    
def get_list_of_deprecated_apps(apps):

    """
    Get a list of URLs from the items.

    Variables: apps (list of item objects)
    
    Returns: List of URLs
    """

    app_list = []
    for app in apps:
        if app.type == "AppBuilder Extension":
            app_list.append(app)
            continue
         # Check if the app has a URL
        if app.url is not None:
            app_url = app.url.lower() # Convert URL to lower case for case insensitive comparison
            if "/apps" in app_url:
                #search for deprecated apps in the URL
                if any(a in app_url for a in deprecated_portal_apps):
                    app_list.append(app)
    return app_list

def identify_deprecated_apps_q(queue, gis, results):
    """
    Helper function for identifying deprecated apps.

    Variables: 
    queue (Queue object for threading)
    gis (GIS object)
    results (list to store results)
    
    returns: None, but appends results to the results list
    
    """
    while not queue.empty():
        try:
            work = queue.get()
            if work is None:
                break
            app = work[1]
            deprecated_rows = []
            numberOfSharedGroups, groups_ = get_shared_groups(app)
            owner = app.owner
            app_url_lower = app.url.lower()
            deprecated_rows.append({
                "item_id": app.id,
                "title": app.title,
                "snippet": app.snippet,
                "type": app.type,
                "access": app.access,
                "url": app.url,
                "tags": array_to_string(app.tags),
                "typeKeywords": array_to_string(app.typeKeywords),
                "itemUrl": build_item_Url(app.id),
                "numViews": app.numViews,
                "modified": convert_epoch_to_datetime(app.modified),
                "lastEditDate": convert_epoch_to_datetime(app.modified),
                #lastViewed is only available in ArcGIS Online
                "lastViewed": convert_epoch_to_datetime(app.lastViewed),
                "created": convert_epoch_to_datetime(app.created),
                "protected": get_is_protected(app),
                "contentStatus": app.content_status,
                "owner": owner,
                "numberOfSharedGroups": numberOfSharedGroups,
                "groups_": groups_
            })
            queue.task_done()
            if deprecated_rows:
                results.append(pd.DataFrame(deprecated_rows))
        except Exception as e:
            print(f"Error processing item: {e}")
            traceback.print_exc()

def identify_deprecated_apps(app_list, gis, num_threads=10):
    """
    Identify deprecated apps using threading.
    Variables: app_list (list of item objects), gis (GIS object), num_threads (number of threads to use)
    Returns: DataFrame containing deprecated apps or None if no deprecated apps found
    
    """
    from queue import Queue
    from threading import Thread
    try:
        queue = Queue()
        results = []

        for i, app in enumerate(app_list):
            queue.put((i, app))

        threads = []
        for _ in range(num_threads):
            worker = Thread(target=identify_deprecated_apps_q, args=(queue, gis, results))
            worker.start()
            threads.append(worker)

        queue.join()

        for worker in threads:
            worker.join()

        if results:
            return pd.concat(results, ignore_index=True)
        else:
            return None

    except Exception as e:
        print(f"Error processing items: {e}")
        traceback.print_exc()
    
        

def add_dataframe_to_csv(df, csv_file):

    """
    Export the DataFrame to a CSV file.
    
    Variables: df (DataFrame to export), csv_file (CSV file path)
    """
    try:
        df.to_csv(csv_file, mode='w', header=True)
    except Exception as e:
        print(f"Error writing to CSV: {e}")
        traceback.print_exc()

def checkProxy(portalUrl,token,scanResults):

    """
    Check if proxy restrictions are defined in the Portal security configuration.
    
    Variables: portalUrl (URL of the Portal), token (authentication token), scanResults (list to store scan results)
    
    """
    from urllib.request import Request, urlopen
    from urllib.parse import urlencode
    from urllib.error import URLError
    import json
    try:
        request = Request(portalUrl + '/portaladmin/security/config?f=json')
        request.add_header('Referer', 'portalScan')
        request.add_header('X-Esri-Authorization', 'Bearer ' + token)
        response = urlopen(request)
        secConfig = json.loads(response.read().decode("utf-8"))
        if 'error' in secConfig.keys():
            print('Error checking Portal proxy restrictions\n{}'.format(secConfig['error']))
        elif not secConfig.get('allowedProxyHosts', '') :
            # Logic to help identify recommended hosts
            recProxyHosts = []
            # Check for federated Servers
            params = {'f': 'json'}
            request = Request(portalUrl + '/portaladmin/federation/servers?{}'.format(urlencode(params)))
            request.add_header('Referer', 'portalScan')
            request.add_header('X-Esri-Authorization', 'Bearer ' + token)
            response = urlopen(request)
            fedServers = json.loads(response.read().decode("utf-8"))
            for server in fedServers.get('servers', []):
                recProxyHosts.append(server.get('url').split('/')[2].split(':')[0])
                recProxyHosts.append(server.get('adminUrl').split('/')[2].split(':')[0])
            # Check for service proxies with saved credentials
            nextStart = 1
            while nextStart > 0:
                params = {'start': nextStart,
                          'q': 'orgid:0123456789ABCDEF typekeywords:("Service Proxy")',
                          'num': 100,
                          'f': 'json'}
                request = Request(portalUrl + '/sharing/rest/search?{}'.format(urlencode(params)))
                request.add_header('Referer', 'portalScan')
                request.add_header('X-Esri-Authorization', 'Bearer ' + token)
                response = urlopen(request)
                proxyItems = json.loads(response.read().decode("utf-8"))
                for item in proxyItems.get('results', []):
                    sourceUrl = item.get('sourceUrl', '')
                    if sourceUrl.startswith(('http://', 'https://')) and '.arcgis.com' not in sourceUrl:
                        recProxyHosts.append(sourceUrl.split('/')[2].split(':')[0])
                        infoUrl = sourceUrl.split('/rest/services/')[0] + '/rest/info?f=json'
                        request = Request(infoUrl)
                        try:
                            response = urlopen(request)
                        except URLError:
                            pass
                        else:
                            infoJson = json.loads(response.read().decode("utf-8"))
                            if 'owningSystemUrl' in infoJson:
                                recProxyHosts.append(infoJson['owningSystemUrl'].split('/')[2].split(':')[0])
                nextStart = proxyItems.get('nextStart', 0)
            # Check for KML items
            nextStart = 1
            while nextStart > 0:
                params = {'start': nextStart,
                          'q': 'orgid:0123456789ABCDEF typekeywords:("kml")',
                          'num': 100,
                          'f': 'json'}
                request = Request(portalUrl + '/sharing/rest/search?{}'.format(urlencode(params)))
                request.add_header('Referer', 'portalScan')
                request.add_header('X-Esri-Authorization', 'Bearer ' + token)
                response = urlopen(request)
                kmlItems = json.loads(response.read().decode("utf-8"))
                for item in kmlItems.get('results', []):
                    kmlUrl = item.get('url', '')
                    if kmlUrl.startswith(('http://', 'https://')) and '.arcgis.com' not in kmlUrl:
                        recProxyHosts.append(kmlUrl.split('/')[2].split(':')[0])
                nextStart = kmlItems.get('nextStart', 0)
            # Check for web maps with GeoRSS or KML layers
            nextStart = 1
            while nextStart > 0:
                params = {'start': nextStart,
                          'q': 'orgid:0123456789ABCDEF type:("Web Map")',
                          'num': 100,
                          'f': 'json'}
                request = Request(portalUrl + '/sharing/rest/search?{}'.format(urlencode(params)))
                request.add_header('Referer', 'portalScan')
                request.add_header('X-Esri-Authorization', 'Bearer ' + token)
                response = urlopen(request)
                mapItems = json.loads(response.read().decode("utf-8"))
                for item in mapItems.get('results', []):
                    mapId = item.get('id', '')
                    if mapId:
                        request = Request(portalUrl + '/sharing/rest/content/items/{}/data'.format(mapId))
                        request.add_header('Referer', 'portalScan')
                        request.add_header('X-Esri-Authorization', 'Bearer ' + token)
                        response = urlopen(request)
                        webmapJson = json.loads(response.read().decode("utf-8"))
                        if 'operationalLayers' in webmapJson:
                            for layer in webmapJson['operationalLayers']:
                                if layer.get('layerType', '') in ('GeoRSS', 'KML') and layer.get('url', '').startswith(('http://', 'https://')):
                                    recProxyHosts.append(layer['url'].split('/')[2].split(':')[0])
                nextStart = mapItems.get('nextStart', 0)
            # Remove references to the Portal hostname
            params = {'f': 'json'}
            request = Request(portalUrl + '/sharing/rest/portals/self?{}'.format(urlencode(params)))
            request.add_header('Referer', 'portalScan')
            request.add_header('X-Esri-Authorization', 'Bearer ' + token)
            response = urlopen(request)
            portalWAUrl = json.loads(response.read().decode("utf-8")).get('portalHostname')
            recProxyHostsSet = set(recProxyHosts)
            recProxyHostsSet.discard(portalUrl.split('/')[2].split(':')[0])
            recProxyHostsSet.discard(portalWAUrl.split('/')[0])
            scanResults.append({'id':'PS01', 'level':'Critical', 'test':'Proxy restrictions', 'result':'Proxy restrictions not set', 'recommended':recProxyHostsSet})
    except Exception as e:
        print('Error checking Portal proxy restrictions\n{}'.format(e))

def main():

    """
    Main function to connect to the GIS, search for items, identify deprecated apps, and save results to CSV.
    """
    try:
        #Connect to Portal with username and password
        gis = GIS(ORG_URL, USERNAME, PASSWORD)
        print(f"Connected to GIS: {gis.properties.portalHostname}")
        
        # convert the deprecated portal apps to lower case for faster case insensitive comparison
        for i in range(len(deprecated_portal_apps)):
            deprecated_portal_apps[i] = deprecated_portal_apps[i].lower()
        
        #Check proxy restrictions
        scanResults = []
        checkProxy(ORG_URL,gis._con.token,scanResults)
        if scanResults:
            print(f"Proxy restriction issues found: {scanResults}")
        else:
            print("No proxy restriction issues found.")

        # Search for items
        items = gis.content.search(query=QUERY_PARAM, max_items=10000)

        # Identify deprecated apps
        list_of_deprecated_apps = get_list_of_deprecated_apps(items)
        deprecated_app_df = identify_deprecated_apps(list_of_deprecated_apps, gis)

        # Combine all results into a single DataFrame
        if deprecated_app_df is not None and not deprecated_app_df.empty:
            add_dataframe_to_csv(deprecated_app_df, CSV_TABLE)
            print(f"Results saved to {CSV_TABLE}")
        else:
            print("No deprecated apps found.")
    except Exception as e:
        print(f"An error occurred: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    start_time = time.time()
    main()
    end_time = time.time()
    print(f"Script completed in {end_time - start_time:.2f} seconds.")