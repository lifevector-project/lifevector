from fractional_indexing import generate_key_between

from lifevector.models.roles import Role
from lifevector.repositories.role_repository import RoleRepository

NAME_LEN = 50
DESCRIPTION_LEN = 300


class RoleService:
    def __init__(self):
        self.role_repository = RoleRepository()

    def _generate_sort_order(self) -> str:
        """Generates sort order"""

        # Storing first and last id of roles
        end = self.role_repository.get_last_sort_order()

        # Generating id for role
        return generate_key_between(end, None)

    def _validate_description(self, description: str) -> None:
        """Validate description"""
        if not isinstance(description, str) or len(description) > DESCRIPTION_LEN:
            raise ValueError(
                f"Description must be a {DESCRIPTION_LEN} characters string"
            )

    def _validate_id(self, id: int) -> None:
        """Validates role id"""
        if not isinstance(id, int):
            raise TypeError("id must be an integer")

        if id <= 0:
            raise ValueError("id must be a positive integer")

    def _validate_name(self, name: str) -> None:
        """Validate that the string is valid"""

        # Validate string is not empty
        if not isinstance(name, str) or not name or name.isspace():
            raise ValueError("Name must be a string")

        # Validate string length
        if len(name) > NAME_LEN:
            raise ValueError(f"Name must be under {NAME_LEN} characters")

    def activate(self, id: int) -> None:
        """Changes the active state of a role"""

        self._validate_id(id)

        # Activating a role
        return self.role_repository.activate(id)

    def add_role(
        self,
        name: str,
        description: str = "",
    ) -> None:
        """Adds a new role"""

        # Validate name
        self._validate_name(name)

        # Validate description
        self._validate_description(description)

        # Generate sort_order
        sort_order = self._generate_sort_order()

        # Making a Role dataclass
        role = Role(name=name, description=description, sort_order=sort_order)

        # Add role in database
        self.role_repository.add_role(role)

    def deactivate(self, id: int) -> None:
        """Deactivates a role"""
        self._validate_id(id)

        # Deactivates a role
        return self.role_repository.deactivate(id)

    def get_all_roles(self) -> list[Role] | None:
        """Returns a list of roles"""
        return self.role_repository.get_all_roles()

    def get_role(self, id: int) -> Role | None:
        """Returns the specified role"""
        # Validate id
        self._validate_id(id)

        return self.role_repository.get_role(id)

    def remove_role(self, id: int) -> None:
        """Removes a role"""

        # Validate id
        self._validate_id(id)

        self.role_repository.remove_role(id)

    def remove_all_roles(self, status: str = "active") -> None:
        """Removes all roles"""

        # Validates status
        if status not in ("active", "inactive", "all"):
            raise ValueError("Invalid status")

        # Removes Roles
        self.role_repository.remove_all_roles(status=status)

    def set_sort_order(self, id: int, key: str):
        """Update sort order of existing role"""

        # Validate id
        self._validate_id(id)

        # Validate key
        if not isinstance(key,str):
            raise TypeError("key must be string")

        self.role_repository.set_sort_order(id,key)
      
    def update_role(
        self,
        id: int,
        name: str | None = None,
        description: str | None = None,
    ) -> None:
        """Modify existing role"""

        # Checks whether name or description is provided
        if name is None and description is None:
            raise ValueError("Atleast argument name or description must be provided")

        # Validate arguments
        self._validate_id(id)
        role = self.get_role(id)

        if role is None:
            raise ValueError("id is not valid")

        if name is not None:
            self._validate_name(name)
            role.name = name

        if description is not None:
            self._validate_description(description)
            role.description = description

        # Modify role in database
        self.role_repository.update_role(role)
