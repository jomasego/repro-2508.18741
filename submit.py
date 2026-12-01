"""Submit the reproduction to the deployed app without holding a client connection.

    python3 submit.py

The deployed function runs server-side and writes artifacts to the
`softbrm-repro-results` volume, so a local network drop cannot cancel it.
"""

import modal

fn = modal.Function.from_name("softbrm-repro-2508.18741", "reproduce")
call = fn.spawn(smoke=False)
print("submitted:", call.object_id)
