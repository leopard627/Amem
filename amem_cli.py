"""Run one Amem JSON operation from stdin for the subject fixed by the caller."""
import argparse
import json
import os
import sys

from amem_client import AmemClient, AmemError


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    withdrawal = parser.add_mutually_exclusive_group()
    withdrawal.add_argument("--withdraw-all", action="store_true", help="Erase this subject's preferences and business memories")
    withdrawal.add_argument("--withdraw", action="store_true", help="Erase this subject's business memories")
    parser.add_argument("--project-model", action="store_true", help="Use the selected project provider for text generation")
    options = parser.parse_args()
    try:
        client = AmemClient(os.environ["ALPROUTER_API_KEY"], os.environ["AMEM_SUBJECT_ID"],
                            os.getenv("AMEM_SUBJECT_KIND", "user"),
                            os.getenv("ALPROUTER_BASE_URL", "https://alprouter.com/api/v1"))
        if options.withdraw_all:
            result = client.withdraw_all()
        elif options.withdraw:
            result = client.withdraw()
        else:
            result = client.run(json.load(sys.stdin), project_model=options.project_model)
        print(json.dumps(result, ensure_ascii=False))
    except AmemError as error:
        parser.exit(1, f"Amem request failed ({error.status}, {error.code}): {error.message}\n")
    except (KeyError, ValueError):
        parser.exit(2, "Provide valid input JSON and configure the project credential and subject.\n")


if __name__ == "__main__":
    main()
