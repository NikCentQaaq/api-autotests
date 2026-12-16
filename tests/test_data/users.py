import pytest




INVALID_UUID_FORMAT = (
    'invalid-id',
    'Input should be a valid UUID, invalid character: expected an optional prefix of `urn:uuid:` followed by [0-9a-fA-F-], found `i` at 1',
    'invalid character: expected an optional prefix of `urn:uuid:` followed by [0-9a-fA-F-], found `i` at 1'
)

INVALID_UUID_LENGTH = (
    '123',
    'Input should be a valid UUID, invalid length: expected length 32 for simple format, found 3',
    'invalid length: expected length 32 for simple format, found 3'
)

INVALID_UUID_CASES = [
    pytest.param(*INVALID_UUID_FORMAT, id='invalid UUID format'),
    pytest.param(*INVALID_UUID_LENGTH, id='invalid UUID length')
]