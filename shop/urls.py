from django.urls import path

from . import views

urlpatterns = [
    path('', views.index , name='index'),
    



    path('details/<int:id_article>', views.details , name='details'),
    

# -------GESTION DU PARNIER--------------
    path('panier', views.panier , name='panier'),
    path('update_panier', views.update_panier, name='update_panier'),
# ---------------------------------------------



    path('confirmation', views.confirmation, name='confirmation'),

    path('traitmt_confirmation', views.traitmt_confirmation, name='traitmt_confirmation'),

    # path('verifier-recaptcha', views.verifier_recaptcha, name='verifier-recaptcha'),
    



   


# ----------------GSTION DE LA CONNEXION EN GENERAL et GESTION DE LUSER------
    path('inscription', views.inscription, name='inscription'),

    path('connexion', views.connexion, name='connexion'),
    path('forgetpassword', views.forgetpassword, name='forgetpassword'),
    path('codeconfirmation', views.codeconfirmation, name='codeconfirmation'),
    path('newcodeconfirm', views.newcodeconfirm, name='newcodeconfirm'),

    path('user', views.user, name='user'),
    path('deconnexion', views.deconnexion, name='deconnexion'),
    path('supprimer_compte', views.supprimer_compte, name='supprimer_compte'),
    path('modifier_user', views.modifier_user, name='modifier_user'),

# ----------------------------------------------------------------
   

    path('commandes', views.commandes, name='commandes'),
    path('annule_cmde', views.annule_cmde, name='annule_cmde'),


# =======================GESTION DES REPONSES SERVEURS=========================== 
    path('handel404', views.handel404, name='handel404'),
    path('handel500', views.handel500, name='handel500'),
    path('handel403', views.handel403, name='handel403'),




# ==================================GESTION DE LADMIN===========================
     path('connexion-admin', views.connexion_admin, name='connexion-admin'),
     path('inscription-admin', views.inscription_admin, name='inscription-admin'),

     path('dashboard', views.dashboard, name='dashboard'),
     path('ajouter-article', views.ajouterarticle, name='ajouter-article'),
     path('commandes-attente', views.commandes_attente, name='commandes-attente'),
     path('commandes-confirmees', views.commandes_confirmees, name='commandes-confirmees'),
     path('commandes-livrees', views.commandes_livrees, name='commandes-livrees'),
     path('commandes-annulees', views.commandes_annulees, name='commandes-annulees'),



     path('liste-users', views.liste_users, name='liste-users'),
     path('liste-articles', views.liste_articles, name='liste-articles'),
     path('supprimer-article', views.supprimer_article, name='supprimer-article'),
     path('modifier-article', views.modifier_article, name='modifier-article'),

     path('parametres', views.parametres, name='parametres'),
    path('modifier-info-admin', views.modifier_info_admin, name='modifier-info-admin'),
      
        path('deconnexion-admin', views.deconnexion_admin, name='deconnexion-admin'),
        path('supprimer-compte-admin', views.supprimer_compte_admin, name='supprimer-compte-admin'),

        path('forgetpassword-admin', views.forgetpassword_admin, name='forgetpassword-admin'),
        path('codeconfirmation-admin', views.codeconfirmation_admin, name='codeconfirmation-admin'),
        path('newcodeconfirm-admin', views.newcodeconfirm_admin, name='newcodeconfirm-admin'),


    




    # 2 ==============Lancer le paiement
    path('payer/', views.payer, name='payer'),
    path('webhook/', views.webhook, name='webhook'),




    path('confidentialite/', views.confidentialite, name='confidentialite'),
    path('mentions-legales/', views.mentions_legales, name='mentions-legales'),
    path('cgv/', views.cgv, name='cgv'),



    
]
