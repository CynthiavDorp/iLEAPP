__artifacts_v2__ = {
    "get_biomeLocationVisits": {
        "name": "Biome - Location Visits",
        "description": "Parses location visit entries from biomes",
        "author": "Cynthia van Dorp",
        "creation_date": "2026-07-07",
        "last_update_date": "2026-07-07",
        "requirements": "none",
        "category": "Biome",
        "notes": "",
        "paths": ('*/Biome/streams/restricted/Location.Visit/local/*'),
        "output_types": "standard",
        "artifact_icon": "map-pin"
    }
}

import os
from datetime import timezone
import blackboxprotobuf
from scripts.ccl_segb.ccl_segb import read_segb_file
from scripts.ccl_segb.ccl_segb_common import EntryState
from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc, get_plist_content


@artifact_processor
def get_biomeLocationVisits(context):
    typess = {
        '1': {'type': 'double', 'name': ''},
        '2': {'type': 'int', 'name': ''},
        '3': {
            'type': 'message',
            'message_typedef': {
                '1': {'type': 'double', 'name': ''},
                '2': {'type': 'double', 'name': ''},
                '3': {'type': 'double', 'name': ''},
                '4': {'type': 'double', 'name': ''},
                '5': {'type': 'double', 'name': ''},
                '7': {'type': 'int', 'name': ''},
                '8': {'type': 'int', 'name': ''}
            },
            'name': ''
        },
        '4': {'type': 'double', 'name': ''},
        '5': {'type': 'double', 'name': ''},
        '6': {'type': 'fixed64', 'name': ''},
        '7': {'type': 'int', 'name': ''},
        '8': {
            'type': 'message',
            'message_typedef': {
                '1': {'type': 'str', 'name': ''},
                '2': {'type': 'int', 'name': ''},
                '3': {'type': 'int', 'name': ''},
                '4': {'type': 'int', 'name': ''},
                '5': {
                    'type': 'message',
                    'message_typedef': {
                        '1': {'type': 'str', 'name': ''},
                        '2': {'type': 'str', 'name': ''},
                        '3': {'type': 'str', 'name': ''},
                    }
                }
            },
            'name': ''
        }
    }

    data_list = []
    for file_found in context.get_files_found():
        file_found = str(file_found)
        filename = os.path.basename(file_found)
        if filename.startswith('.'):
            continue
        if os.path.isfile(file_found):
            if 'tombstone' in file_found:
                continue
            else:
                print("File found: ", file_found)
        else:
            continue

        for record in read_segb_file(file_found):
            ts = record.timestamp1
            ts = ts.replace(tzinfo=timezone.utc)

            if record.state == EntryState.Written:
                protostuff, _ = blackboxprotobuf.decode_message(record.data, typess)

                timestamp_field1 = convert_unix_ts_to_utc(protostuff['1'])
                integer_field2 = protostuff['2']

                # These coordinates don't line up with the address later in the protobuf. Testdata
                lat_field3_1 = protostuff['3']['1']
                lon_field3_2 = protostuff['3']['2']
                unknown_field3_3 = protostuff['3']['3']  # Not elevation
                unknown_field3_4 = protostuff['3']['4']
                unknown_field3_5 = protostuff['3']['5']
                unknown_field3_7 = protostuff['3']['7']
                unknown_field3_8 = protostuff['3']['8']

                timestamp_field4 = convert_unix_ts_to_utc(protostuff['4'])
                timestamp_field5 = convert_unix_ts_to_utc(protostuff['5'])
                unknown_field6 = protostuff['6']
                integer_field7 = protostuff['7']

                uid_field8_1 = protostuff['8']['1']
                unknown_field8_2 = protostuff['8']['2']
                unknown_field8_3 = protostuff['8']['3']
                unknown_field8_4 = protostuff['8']['4']
                uid_field8_5_1 = protostuff['8']['5']['1']
                location_name_field8_5_2 = protostuff['8']['5']['2']
                location_address_field_8_5_3 = protostuff['8']['5']['3']

                data_list.append((ts, record.state.name, timestamp_field1, integer_field2, lat_field3_1, lon_field3_2,
                                  unknown_field3_3, unknown_field3_4, unknown_field3_5, unknown_field3_7,
                                  unknown_field3_8, timestamp_field4, timestamp_field5, unknown_field6, integer_field7,
                                  uid_field8_1, unknown_field8_2, unknown_field8_3, unknown_field8_4, uid_field8_5_1,
                                  location_name_field8_5_2, location_address_field_8_5_3, filename))

    data_headers = (('SEGB Timestamp', 'datetime'), 'SEGB State', ('Timestamp 1', 'datetime'), 'Unknown 1',
                    'Latitude', 'Longitude', 'Unknown 2', 'Unknown 3', 'Unknown 4', 'Unknown 5', 'Unknown 6',
                    ('Timestamp 2', 'datetime'), ('Timestamp 3', 'datetime'), 'Unknown 7', 'Unknown 8', 'UID 1',
                    'Unknown 9', 'Unknown 10', 'Unknown 11', 'UID 2', 'Location name', 'Location address', 'Filename')

    return data_headers, data_list, 'see Filename for more info'
