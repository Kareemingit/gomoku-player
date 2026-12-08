from dataclasses import dataclass, field
from typing import List



@dataclass
class BoardLine:

    nodes: List[int]

    node_set: set[int] = field(init=False)

    def __post_init__(self):
        self.node_set = set(self.nodes)

    def contains(self, node: int) ->bool:
        return node in self.node_set

        

