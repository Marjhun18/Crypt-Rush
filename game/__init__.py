"""CRYPT RUSH game package, composed from four developer-owned feature rooms."""
from .rooms.role1_onnillou_meta.menu import MetaMixin
from .rooms.role2_justin_skills.skills import SkillsMixin
from .rooms.role2_justin_skills.expansion import ExpansionMixin
from .rooms.role3_patrick_world.world import WorldMixin
from .rooms.role4_marjhun_integration.core import CoreMixin, main
from .rooms.role4_marjhun_integration.ui import UIMixin


class Game(CoreMixin, MetaMixin, ExpansionMixin, SkillsMixin, WorldMixin, UIMixin):
    """Composed game facade; feature implementations live in rooms/."""
    pass


__all__ = ["Game", "main"]
