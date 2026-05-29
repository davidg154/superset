# Licensed to the Apache Software Foundation (ASF) under one
# or more contributor license agreements.  See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership.  The ASF licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License.  You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied.  See the License for the
# specific language governing permissions and limitations
# under the License.
"""Tests for ORDINAL_MAP and handle_nth_of in date_parser."""

import pytest

from superset.utils.date_parser import handle_nth_of, ORDINAL_MAP


@pytest.mark.parametrize(
    "word,expected",
    [
        ("first", 1),
        ("1st", 1),
        ("second", 2),
        ("2nd", 2),
        ("third", 3),
        ("3rd", 3),
        ("fourth", 4),
        ("4th", 4),
        ("fifth", 5),
        ("5th", 5),
    ],
)
def test_ordinal_map_contains_expected_entries(word: str, expected: int) -> None:
    assert ORDINAL_MAP[word] == expected


@pytest.mark.parametrize(
    "word,expected",
    [
        ("First", 1),
        ("SECOND", 2),
        ("Third", 3),
    ],
)
def test_ordinal_map_case_insensitive_lookup(word: str, expected: int) -> None:
    assert ORDINAL_MAP[word.lower()] == expected


def test_handle_nth_of_second_week_of_year() -> None:
    result = handle_nth_of("second", "week", "this", "year", None)
    assert "DATEADD" in result
    assert "1, week" in result
    assert " : " in result


def test_handle_nth_of_third_day_of_month() -> None:
    result = handle_nth_of("third", "day", "this", "month", None)
    assert "DATEADD" in result
    assert "2, day" in result
    assert " : " in result


def test_handle_nth_of_first_of_month_returns_single_date() -> None:
    result = handle_nth_of("first", None, "this", "month", None)
    assert " : " not in result
    assert "DATETRUNC" in result


def test_handle_nth_of_first_week_no_offset() -> None:
    result = handle_nth_of("first", "week", "this", "year", None)
    assert " : " in result
    parts = result.split(" : ")
    assert "DATETRUNC" in parts[0]
    assert "DATEADD" not in parts[0]


def test_handle_nth_of_numeric_ordinal() -> None:
    result = handle_nth_of("3", "week", "this", "year", None)
    assert "DATEADD" in result
    assert "2, week" in result


def test_handle_nth_of_unknown_word_defaults_to_1() -> None:
    result = handle_nth_of("zeroth", None, "this", "month", None)
    assert "DATETRUNC" in result
    assert " : " not in result
