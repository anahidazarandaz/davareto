from rest_framework.permissions import BasePermission



class IsClient(BasePermission):
     def has_permission(self, request, view):
          return request.user.is_authenticated and request.user.role=='client'
     


class IsAdmin(BasePermission):
     def has_permission(self, request, view):
          return request.user.is_authenticated and request.user.role=='admin'
     

class IsAribiter(BasePermission):
     def has_permission(self, request, view):
          return request.user.is_authenticated and request.user.role=='arbiter'
     

class ArbiterChengePassword(BasePermission):
     def has_permission(self, request, view):
          user_id = view.kwargs.get('id')
     
          return (
               request.user.is_authenticated and 
               str(request.user.id) == str(user_id) and 
               request.user.role == 'arbiter'
          )