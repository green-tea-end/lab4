def user_role(request):
    role = 'Пользователь'
    if request.user.is_superuser:
        role = 'Администратор'
    elif request.user.is_staff:
        role = 'Модератор'
    return {'user_role': role}