from arcgis.gis import GIS
import traceback
import time
import pandas as pd
from datetime import datetime

# Define variables for GIS Connection, query parameters, CSV file, and owner lookup
org_url = input("Enter your full Organization URL: ")
username = input("Enter your admin username: ")
password = input("Enter your admin password: ")
query_param = 'type:"Web Mapping Application"'
csv_table = f"deprecated_apps_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
owner_lookup = {}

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

# convert the deprecated portal apps to lower case for faster case insensitive comparison
for i in range(len(deprecated_portal_apps)):
    deprecated_portal_apps[i] = deprecated_portal_apps[i].lower()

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

    return f"{org_url}home/item.html?id={itemId}"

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

    if owner in owner_lookup:
        return owner_lookup[owner]
    else:
        try:
            user = gis.users.get(owner)
            if user is not None:
                categories = user.categories
                if categories is not None and len(categories) > 0:
                    str_categories = array_to_string(categories)
                    owner_lookup[owner] = str_categories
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
            owner_categories = get_owner_categories(owner, gis)
            app_url_lower = app.url.lower()
            if "/apps" in app_url_lower and any(a in app_url_lower for a in deprecated_portal_apps):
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
                    "lastViewed": convert_epoch_to_datetime(app.lastViewed),
                    "created": convert_epoch_to_datetime(app.created),
                    "protected": get_is_protected(app),
                    "contentStatus": app.content_status,
                    "owner": owner,
                    "Owner_Category": owner_categories,
                    "numberOfSharedGroups": numberOfSharedGroups,
                    "groups_": groups_,
                    "deleted": "",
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

def main():

    """
    Main function to connect to the GIS, search for items, identify deprecated apps, and save results to CSV.
    """
    try:
        #Connect to Portal with username and password
        gis = GIS(org_url, username, password)

        #print(f"Connected to Portal: {gis.properties['urlKey']}.{gis.properties['customBaseUrl']} as {gis.users.me.username}")

        # Search for items
        items = gis.content.search(query=query_param)
        print(f"Found {len(items)} items matching the query.")

        # Identify deprecated apps
        list_of_deprecated_apps = get_list_of_deprecated_apps(items)
        deprecated_app_df = identify_deprecated_apps(list_of_deprecated_apps, gis)

        # Combine all results into a single DataFrame
        if deprecated_app_df is not None and not deprecated_app_df.empty:
            add_dataframe_to_csv(deprecated_app_df, csv_table)
            print(f"Results saved to {csv_table}")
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