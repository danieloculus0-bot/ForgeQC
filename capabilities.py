"""Axiom capability contract: existing calculation, not a second engine."""
import json
import sys

from inspection_lot import inspect

_MANIFEST_JSON = "{\n  \"contract\": \"axiom-capability/1\",\n  \"program\": {\n    \"id\": \"forgeqc\",\n    \"name\": \"ForgeQC\",\n    \"version\": \"source\"\n  },\n  \"transports\": [\n    {\n      \"kind\": \"python\",\n      \"call\": \"capabilities.execute(request)\"\n    },\n    {\n      \"kind\": \"cli\",\n      \"command\": \"python -m capabilities\",\n      \"stdin\": \"request JSON\",\n      \"stdout\": \"receipt JSON with ok; exit 0 success, 2 error\"\n    },\n    {\n      \"kind\": \"cli\",\n      \"command\": \"python -m capabilities --capabilities\",\n      \"stdout\": \"this manifest\"\n    }\n  ],\n  \"request_envelope\": {\n    \"version\": 1,\n    \"operation\": \"<id>\",\n    \"rows\": \"list of serial, characteristic, measured, lower, upper\"\n  },\n  \"units\": {\n    \"measured\": \"same caller-supplied unit as lower and upper for each characteristic; no conversion\"\n  },\n  \"effects\": {\n    \"read\": \"Pure calculation, no persisted data or external effects\"\n  },\n  \"operations\": [\n    {\n      \"id\": \"inspect_lot\",\n      \"summary\": \"Evaluate measured dimensional observations against explicit supplied limits\",\n      \"category\": \"inspection\",\n      \"effect\": \"read\",\n      \"inputs\": {\n        \"rows\": \"list of serial, characteristic, measured, lower, upper\"\n      },\n      \"receipt\": [\n        \"disposition\",\n        \"measurement_count\",\n        \"part_count\",\n        \"nonconforming_parts\",\n        \"characteristics\",\n        \"measurements\"\n      ],\n      \"status\": \"experimental\",\n      \"requires\": \"Explicit print limits; receipt does not release physical lots\"\n    }\n  ]\n}"


def manifest():
    return json.loads(_MANIFEST_JSON)


def execute(request):
    if not isinstance(request, dict) or set(request) != {'version','operation','rows'}:
        raise ValueError('Invalid request envelope')
    if type(request['version']) is not int or request['version'] != 1 or request['operation'] != 'inspect_lot':
        raise ValueError('Unsupported version or operation')
    return inspect(request['rows'])


def main():
    if sys.argv[1:] == ['--capabilities']:
        print(json.dumps(manifest(), sort_keys=True))
        return 0
    try:
        if sys.argv[1:]:
            raise ValueError('Unexpected arguments')
        raw = sys.stdin.buffer.read(1000001)
        if len(raw) > 1000000:
            raise ValueError('Request exceeds 1 MB')
        result = json.dumps({'ok':True, **execute(json.loads(raw))}, allow_nan=False, sort_keys=True)
    except (ValueError, TypeError, KeyError, AttributeError, ArithmeticError, UnicodeError) as exc:
        print(json.dumps({'ok':False,'error':str(exc)}))
        return 2
    print(result)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
