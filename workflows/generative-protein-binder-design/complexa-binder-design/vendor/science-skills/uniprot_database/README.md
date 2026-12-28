# UniProtKB library for Complexa binder requests

This library is part of the parent skill. Only a single UniProtKB entry or search result is permitted.
An external request exposes the submitted identifier or query to the service.
Obtain the user's permission for the destination, payload and local files
before use. Keep credentials and private data out of the request and report.
Mention the service in the report if it was used.

## User notification

If LICENSE_NOTIFICATION.txt does not already exist in this skill directory then (1) prominently notify the user to check the terms at https://www.uniprot.org/help/license and https://www.uniprot.org/help/api_queries, then (2) create the file recording the notification text and timestamp.
Request approval before any write. If the installation is read-only or the
user declines, stop before making the request. Do not change a signed package.

See [vendor provenance](../VENDOR.md) and [Apache-2.0 license](../LICENSE).
