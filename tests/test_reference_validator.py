from app.schemas.generate import ReferenceItem
from app.services.reference_validator import validate_references


def test_validate_references_with_valid_urls() -> None:
    refs = [
        ReferenceItem(
            title="Paper A",
            url="https://example.org/paper-a",
            doi=None,
            year=2025,
            source="mock",
        ),
        ReferenceItem(
            title="Paper B",
            url="http://example.org/paper-b",
            doi=None,
            year=2024,
            source="mock",
        ),
    ]

    result = validate_references(refs)
    assert result.totalReferences == 2
    assert result.validUrlCount == 2
    assert result.validDoiCount == 0
    assert result.invalidReferenceCount == 0


def test_validate_references_invalid_doi_and_url() -> None:
    refs = [
        ReferenceItem(
            title="Bad Ref",
            url="not-a-url",
            doi="bad-doi",
            year=2022,
            source="mock",
        )
    ]

    result = validate_references(refs)
    assert result.totalReferences == 1
    assert result.validUrlCount == 0
    assert result.validDoiCount == 0
    assert result.invalidReferenceCount == 1
    assert result.invalidReferences[0].title == "Bad Ref"

