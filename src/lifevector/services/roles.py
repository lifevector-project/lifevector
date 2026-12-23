from typing import Literal

from fractional_indexing import generate_key_between

from lifevector.models.roles import Role
from lifevector.repositories.role_repository import RoleRepository

NAME_LEN = 50
DESCRIPTION_LEN = 300


class RoleService:
    def __init__(self, role_repository: RoleRepository | None = None) -> None:
        if role_repository is not None:
            self.role_repository = role_repository
        else:
            self.role_repository = RoleRepository()

    def _generate_sort_order(
        self, start: str | None = None, end: str | None = None
    ) -> str:
        """Generates sort order"""

        # If no start or end point given then generate sort order for last
        if start is None and end is None:
            # Getting the id of last item
            end = self.role_repository.get_last_sort_order()

            # generating sort order
            return generate_key_between(end, None)

        return generate_key_between(start, end)

    def _require_id(self, role: Role) -> int:
        """Ensures role has id"""
        if role.id is None:
            raise ValueError("Role must have an id")
        self._validate_id(role.id)
        return role.id

    def _validate_description(self, description: str) -> None:
        """Validate description"""
        if len(description) > DESCRIPTION_LEN:
            raise ValueError(
                f"Description must be under {DESCRIPTION_LEN} characters string"
            )

    def _validate_id(self, id: int) -> None:
        """Validates role id"""

        if id <= 0:
            raise ValueError("id must be a positive integer")

    def _validate_name(self, name: str) -> None:
        """Validate that the string is valid"""

        # Validate string is not empty
        if not name or name.isspace():
            raise ValueError("Name should not be empty or only whitespace")

        # Validate string length
        if len(name) > NAME_LEN:
            raise ValueError(f"Name must be under {NAME_LEN} characters")

    def activate(self, role: Role) -> None:
        """Changes the active state of a role"""
        role_id = self._require_id(role)

        # Activating a role
        self.role_repository.activate(role_id)
        role.is_active = True

    def add_role(
        self,
        name: str,
        description: str = "",
    ) -> Role:
        """Adds a new role"""

        # Validate name
        name = name.strip()
        self._validate_name(name)

        # Validate description
        self._validate_description(description)

        # Generate sort_order
        sort_order = self._generate_sort_order()

        # Making a Role dataclass
        role = Role(name=name, description=description, sort_order=sort_order)

        # Add role in database
        self.role_repository.add_role(role)

        return role

    def deactivate(self, role: Role) -> None:
        """Deactivates a role"""
        # Deactivates a role
        role_id = self._require_id(role)
        self.role_repository.deactivate(role_id)
        role.is_active = False

    def get_all_roles(self) -> list[Role] | None:
        """Returns a list of roles"""
        return self.role_repository.get_all_roles()

    def get_role(self, id: int) -> Role | None:
        """Returns the specified role"""
        # Validate id
        self._validate_id(id)

        return self.role_repository.get_role(id)

    def remove_role(self, role: Role) -> None:
        """Removes a role"""

        # Validate id
        role_id = self._require_id(role)

        self.role_repository.remove_role(role_id)

    def remove_all_roles(
        self,
        status: Literal["active", "inactive", "all"] = "all"
    ) -> None:
        """Removes all roles"""

        # Validates status
        if status not in ("active", "inactive", "all"):
            raise ValueError("Invalid status")

        # Removes Roles
        self.role_repository.remove_all_roles(status=status)

    def set_sort_order(
        self, role: Role, start: str | None = None, end: str | None = None
    ) -> None:
        """Update sort order of existing role"""

        role_id = self._require_id(role)

        key = self._generate_sort_order(start, end)

        self.role_repository.set_sort_order(role_id, key)
        role.sort_order = key

    def update_role(
        self,
        role: Role,
        name: str | None = None,
        description: str | None = None,
    ) -> None:
        """Modify existing role"""

        # Checks whether name or description is provided
        if name is None and description is None:
            raise ValueError("At least argument name or description must be provided")

        # Validate arguments
        self._require_id(role)

        if name is not None:
            self._validate_name(name)
            role.name = name

        if description is not None:
            self._validate_description(description)
            role.description = description

        # Modify role in database
        self.role_repository.update_role(role)
