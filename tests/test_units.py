import pytest

from app.metrics import DESC_RANGE, TITLE_RANGE, length_status
from app.parser import parse_html
from app.urls import InvalidURLError, normalize_input_url, site_key


@pytest.mark.parametrize("n,expected", [(0, "missing"), (29, "too_short"), (30, "ok"), (60, "ok"), (61, "too_long")])
def test_title_length_boundaries_are_inclusive(n, expected):
    assert length_status("a" * n, *TITLE_RANGE) == expected


@pytest.mark.parametrize("n,expected", [(69, "too_short"), (70, "ok"), (160, "ok"), (161, "too_long")])
def test_meta_description_length_boundaries_are_inclusive(n, expected):
    assert length_status("a" * n, *DESC_RANGE) == expected


def test_parser_extracts_facts_and_ignores_svg_title_and_empty_h1():
    html = """<html><head><title>  Hello
       World </title><meta NAME="Description" content=" Some   text "></head>
    <body><svg><title>icon</title></svg><h1>One</h1><h1>   </h1>
    <script type="application/ld+json">{"@graph":[{"@type":"Product"},{"@type":["Offer","Thing"]}]}</script>
    <a href="/a#x">a</a><a href="/a">dup</a><a href="mailto:x@y.z">m</a><a href="javascript:void(0)">j</a></body></html>"""
    p = parse_html(html, "https://site.test/dir/")
    assert p.title == "Hello World"            # whitespace collapsed
    assert p.meta_description == "Some text"   # attribute name case-insensitive
    assert p.h1_count == 1                      # empty H1 ignored
    assert p.jsonld_valid == 1 and set(p.jsonld_types) == {"Product", "Offer", "Thing"}
    assert p.links == ["https://site.test/a"]   # fragment stripped, duplicates merged, mailto/javascript dropped


def test_site_key_treats_www_as_same_site():
    assert site_key("WWW.Example.com.") == site_key("example.com")


def test_url_normalisation_adds_scheme_and_lowercases():
    assert normalize_input_url(" Example.COM ") == "https://example.com/"


@pytest.mark.parametrize("bad", ["", "   ", "ftp://example.com", "javascript:alert(1)", "https://user:pw@example.com",
                                 "http://exa mple.com", "https://example.com:notaport", "localhost"])
def test_invalid_urls_rejected(bad):
    with pytest.raises(InvalidURLError):
        normalize_input_url(bad)
