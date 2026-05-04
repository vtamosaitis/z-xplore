from flask import Flask
import requests
import json

app = Flask(__name__)

# See CICSPY on IBM ZXplore
HOST = ""
BASIC_AUTH_KEY = ""
MAX_ITEMS_PER_REQUEST = 15

# define the home route, and the function to run
@app.route("/")
def index():
    getItemsUrl = "http://%s:50780/catalogManager/items?startItemID=" % HOST
    header = {"Authorization" : "Basic %s" % BASIC_AUTH_KEY}

    all_items = []
    ca_inquire_request = {}
    ca_item_count = 0
    ca_last_item_ref = 0
    ca_list_start_ref_set = False
    ca_list_start_ref = 0
    ca_return_code = -1
    current_item_ref = 0
    try:
        while True:
            ca_return_code = -1
            response = requests.get(
                getItemsUrl + "%s" % current_item_ref,
                headers = header
            )

            data = response.json()

            if data.get('errorMessage'):
                print("There was an error")
                break

            response = data.get('DFH0XCMNOperationResponse', {})
            ca_inquire_request = response.get('ca_inquire_request')
            ca_item_count = ca_inquire_request.get('ca_item_count')
            ca_last_item_ref = ca_inquire_request.get('ca_last_item_ref')
            if not ca_list_start_ref_set and 'ca_list_start_ref' in ca_inquire_request:
                ca_list_start_ref = ca_inquire_request.get('ca_list_start_ref')
                ca_list_start_ref_set = True
            ca_return_code = response.get('ca_return_code')

            items = (
                response.get('ca_inquire_request', {})
                    .get('ca_cat_item', [])
            )[:ca_item_count]

            if not items:
                break
            
            all_items.extend(items)
            if len(items) < MAX_ITEMS_PER_REQUEST:
                break
            current_item_ref = int(ca_last_item_ref) + 1
    except Exception as e:
        print("An error occurred:", e)

    return {
        "DFH0XCMNOperationResponse": {
            "ca_inquire_request": {
                "ca_cat_item": all_items,
                "ca_item_count": len(all_items),
                "ca_last_item_ref": ca_last_item_ref,
                "ca_list_start_ref": ca_list_start_ref
            },
            "ca_response_message": "+%s ITEMS RETURNED" % len(all_items),
            "ca_return_code": ca_return_code
        }
    }

if __name__ == "__main__":
    app.run(
        host=HOST,
        port=0
    )