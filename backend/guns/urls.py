from django.urls import path

from . import views


urlpatterns = [
    path('guns/upload/', views.upload_gun, name='upload_gun'),
    path('guns/', views.list_guns, name='list_guns'),
    path('guns/<int:pk>/coordinates/', views.gun_coordinates, name='gun_coordinates'),
    path('sql/query/', views.execute_sql_query, name='execute_sql_query'),
    path('sql/tables/', views.list_available_tables, name='list_available_tables'),
    path('sql/test/', views.test_sql_connection, name='test_sql_connection'),
    path('sql/simple-test/', views.test_simple_query, name='test_simple_query'),
    path('sql/user-test/', views.test_user_query, name='test_user_query'),
]






