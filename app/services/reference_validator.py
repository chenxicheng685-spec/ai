import re
from urllib.parse import urlparse

from app.schemas.generate import InvalidReference, ReferenceItem, ReferenceValidation

DOI_PATTERN = re.compile(r"^10\.\d{4,9}/[-._;()/:A-Z0-9]+$", re.IGNORECASE)


def _is_valid_url(url: str) -> bool:
    try:
        parsed = urlparse(url.strip())
    except ValueError:
        return False
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def _is_valid_doi(doi: str | None) -> bool:
    if not doi:
        return False
    return DOI_PATTERN.match(doi.strip()) is not None


def validate_references(references: list[ReferenceItem]) -> ReferenceValidation:
    invalid_refs: list[InvalidReference] = []
    valid_doi_count = 0
    valid_url_count = 0

    for idx, reference in enumerate(references, start=1):
        has_valid_doi = _is_valid_doi(reference.doi)
        has_valid_url = _is_valid_url(reference.url)

        if has_valid_doi:
            valid_doi_count += 1
        if has_valid_url:
            valid_url_count += 1

        if not has_valid_doi and not has_valid_url:
            invalid_refs.append(
                InvalidReference(
                    index=idx,
                    title=reference.title,
                    reason="Neither DOI nor URL is valid.",
                )
            )

    return ReferenceValidation(
        totalReferences=len(references),
        validDoiCount=valid_doi_count,
        validUrlCount=valid_url_count,
        invalidReferenceCount=len(invalid_refs),
        invalidReferences=invalid_refs,
    )

