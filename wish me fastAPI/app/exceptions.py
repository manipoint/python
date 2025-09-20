class UserError(Exception):
   """Base class for user-related exceptions."""
pass

class UserNotFoundError(UserError):
    def __init__(self,user_id = None):
        message = "User not found" if user_id is None else f"User with id {user_id} not found"
        super().__init__(status_code=404, detail=message)
        
class PasswordMismatchError(UserError):
    def __init__(self):
        super().__init__(status_code=400, detail="Password does not match")

class InvalidPasswordError(UserError):
    def __init__(self):
        super().__init__(status_code=400, detail="Invalid password")        

class AuthenticationError(Exception):
    def __init__(self, message: str = "Could not validate credentials"):
        super().__init__(status_code=401, detail=message)        