"""Allow `python -m droplet_api`."""

import sys

from droplet_api.cli import main

sys.exit(main())
