from rest_framework.permissions import BasePermission


 
     

class IsArbiterOwner(BasePermission):
    def has_permission(self, request, view):
        user_id = view.kwargs.get('id')
    
        return (
            request.user.is_authenticated and 
            str(request.user.id) == str(user_id) and 
            request.user.role == 'arbiter'
        )