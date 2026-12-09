from dataclasses import dataclass
from typing import Literal, TypeAlias

StrOrNull: TypeAlias = str | Literal["null"]
DataList: TypeAlias = list[StrOrNull]


@dataclass
class ColumnData:
    title: DataList
    type: DataList
    address: DataList
    rating: DataList
