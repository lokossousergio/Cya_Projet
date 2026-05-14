from django.db import models

# Create your models here.

class Utilisateurs(models.Model):
   
    nom_prenom=models.CharField(max_length=30)
    telephone=models.CharField(max_length=30)
  
    mail=models.EmailField(max_length=30 ,unique=True)
    password=models.CharField(max_length=25 )
    date_inscription = models.DateTimeField(auto_now_add=True)
# ==============================================
class Articles(models.Model):

    Nom = models.CharField(max_length=20)
    fichier=models.FileField( upload_to='fichier/')
    description= models.CharField(max_length=255)
    categories= models.CharField(max_length=25)

    prix=models.DecimalField(max_digits=10 , decimal_places=2)
    quantity_dispo=models.IntegerField()

import uuid
# ========================================
class Commandes(models.Model):
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    client_shop=models.ForeignKey(Utilisateurs, on_delete=models.CASCADE, related_name='user_client')

    nom_shop=models.CharField(max_length=40)

    prenom_shop=models.CharField(max_length=40)

    telephone_shop=models.CharField(max_length=30)

    mail_shop=models.EmailField(max_length=40 )

    Adresse_shop=models.CharField(max_length=30)

    Departement_shop=models.CharField(max_length=15)

    prix_total_shop=models.IntegerField()

    date_shop=models.DateTimeField(auto_now_add=True)

    statut_shop=models.CharField(max_length=15 , default="ATTENTE")

    type_paiement=models.CharField(max_length=25)

    len_articles=models.IntegerField()

# ==================================================
class Commandes_item(models.Model):
    Commandes_shop=models.ForeignKey(Commandes , on_delete=models.CASCADE , related_name='commandes_eff')
    article_shop=models.ForeignKey(Articles, on_delete=models.CASCADE, related_name='article')
    quantity_shop=models.IntegerField()
    prix_unitaire=models.IntegerField()
    prix_total_article=models.IntegerField()

# ==================================================
class Paiement(models.Model):

    commande = models.ForeignKey(Commandes, on_delete=models.CASCADE, related_name='paiements')

    id_transaction = models.CharField(max_length=255, unique=True)

    montant = models.DecimalField(max_digits=10, decimal_places=2)

    numero = models.CharField(max_length=20)  



    date_pay = models.DateTimeField(auto_now_add=True)

# ========================================================
class Admin(models.Model):

    nom_admin=models.CharField(max_length=30)
    prenom_admin=models.CharField(max_length=30)
    mail_admin=models.EmailField(max_length=30 ,unique=True)
    password_admin=models.CharField(max_length=25 )




    


    
  
# fedamx+5h&4B