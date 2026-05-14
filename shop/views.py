from datetime import datetime
from PIL import Image

from itertools import count
from django.http import Http404
from django.core.exceptions import PermissionDenied

from django.shortcuts import render  , redirect
from django.http import HttpRequest , JsonResponse , HttpResponse
from django.contrib import messages

from.models import Articles , Utilisateurs , Commandes , Commandes_item , Admin , Paiement
from django.core.mail import send_mail
from django.core.mail import EmailMultiAlternatives




from django.contrib.auth.hashers import make_password , check_password

from collections import Counter
# Create your views here.

#     <!-- Cosmétiques
# │
# ├── Soins du visage
# ├── Maquillage
# ├── Soins des cheveux
# ├── Soins du corps
# ├── Parfums
# └── Ongles -->

# -------GESTION DE LA PAGE index ----------------


def taille_panier(request):
    paniers=request.session.get("id_article_shop_total" , [])
    # print(paniers)
    len_panier=0

    for item in paniers:
        len_panier +=int(item['quantite'])
    return len_panier 

    
def index (request):



    

    # appel a la fonction pour la taille du panier
    len_panier=taille_panier(request)

    choice="All Products" 

    articles=Articles.objects.all().order_by("-id").filter(quantity_dispo__gt=0)

    # ---gestion de la barre de recherche-----

    if request.method=="GET":
        search=request.GET.get('search')
      
        if search is not None:
         articles=Articles.objects.filter(Nom__icontains=search ).order_by("-id").filter(quantity_dispo__gt=0)

         if search:
             search=search
         else:
             search=None
     

    return render(request , 'index.html' ,{"articles":articles , "len_panier": len_panier ,'choice':choice , 'search':search})






    

# views.py
# -------GETION DE LENREGISTRMENT DES ARTICLES DANS LE PANIER-------------

def details(request, id_article):
    request.session['id_article']=id_article

    
    
#    ----on verifie si larticle existe ---
    try:
       article=Articles.objects.get(id=id_article)
    except Articles.DoesNotExist:
        raise Http404
# ------------------------------    
    article.categories

    atcle_similar=Articles.objects.filter(categories=article.categories)





    paniers=request.session.get("id_article_shop_total" , [])

    # appel a la fonction pour la taille du panier
    len_panier=taille_panier(request)

    if paniers:
        acces_panier=True
    else:
        acces_panier=False
   

    if "id_article_shop_total" !=None:
        a=len(paniers)
        # print(a)

    #insertion de la quantite de larticle a acheter
    if request.method=="POST":

        id_article_shop=request.POST.get("id_article_shop")
        quantiy_shop=request.POST.get("quantiy")




        # Vérifie si l'article existe déjà dans le panier
        trouve = False
        for item in paniers:
            if item['id'] == id_article_shop:
                item['quantite'] = quantiy_shop  # ⚡ Mise à jour correcte
                trouve = True
                break

        # Si l'article n'existe pas, on l'ajoute
        if not trouve:
            paniers.append({'id': id_article_shop, 'quantite': quantiy_shop})

        # Sauvegarde dans la session
        request.session['id_article_shop_total'] = paniers

        return redirect("details", id_article=id_article)



     

    
            

        


    return render(request, 'shop-detail.html', {'article': article  , 'atcle_similar':atcle_similar, 'panier':acces_panier ,'len_panier':len_panier})



# -------------GESTION DE ARTCLES DANS LE PANIER LES CALCULS DE LA COMMANDES--------

def panier(request):
    id_article=request.session.get('id_article')
    paniers = request.session.get("id_article_shop_total", [])


    if "id_article" not in  request.session:
        id_article=0
  

     # appel a la fonction pour la taille du panier
    len_panier=taille_panier(request)


    article_list = []  # ⚠️ on initialise la liste **avant** la boucle

    total_panier=0
    total_commande=0


    for item in paniers:
        # On récupère l'article correspondant à l'id
        try:
            article = Articles.objects.get(id=item['id'])
        except Articles.DoesNotExist:
            continue  # si l'article n'existe pas, on passe au suivant

        # On ajoute dans la liste avec la bonne quantité
        
        total_commande = article.prix * int(item["quantite"])
        total_panier += int(total_commande)

     
     
        article_list.append({
            "article": article,
            "quantite": item["quantite"],
           
            'total':total_commande,
        

      # ✅ pas item["id"]
        })


    # On envoie la liste complète au template
    return render(request, "panier.html", {"articles": article_list ,'totals':total_panier,'len_panier':len_panier , 'id_article':id_article } )


# GESTION DE LA MODIFICATION DU PANIER ----------------------

def update_panier(request):
    if request.method == "POST":
        action = request.POST.get("action")
        id_article = request.POST.get("id_article")
        new_quantite = request.POST.get("new_quantite")

        paniers = request.session.get("id_article_shop_total", [])

        for item in paniers:
            if str(item['id']) == str(id_article):
                if action == "delete":
                    paniers.remove(item)
                elif action == "plus":
                    item['quantite'] = int(item['quantite']) + 1
                elif action == "minus":
                    item['quantite'] = max(1, int(item['quantite']) - 1)
                else:
                    item['quantite'] = int(new_quantite)
                break

        request.session['id_article_shop_total'] = paniers
  

    return redirect("panier")


# ---GESTION DE LA CONFIRMATIOON DE LA COMMANDE ----------

def confirmation(request):

    if 'user_id' not in request.session:
        request.session['acces_confirmation']=True
        messages.error(request , "Vous devez être connecté pour confirmer votre commande !")
        return redirect('connexion')
   

    
    paniers = request.session.get("id_article_shop_total", [])

    # appel a la fonction pour la taille du panier
    len_panier=taille_panier(request)

    if paniers==[]:
        messages.error(request , "Votre panier est vide veuillez ajouter des articles pour confirmer votre commande !")
        return redirect("panier")
    
    else:


        article_list = []  # ⚠️ on initialise la liste **avant** la boucle

        total_panier=0
        total_commande=0
    

        for item in paniers:
            # On récupère l'article correspondant à l'id
            try:
                article = Articles.objects.get(id=item['id'])
            except Articles.DoesNotExist:
                continue  # si l'article n'existe pas, on passe au suivant

            # On ajoute dans la liste avec la bonne quantité
            
            total_commande = article.prix * int(item["quantite"])
            total_panier += int(total_commande)

            article_list.append({
                "article": article,
                "quantite": item["quantite"],
             
            
                'total':total_commande,
            

        # ✅ pas item["id"]
            })


    # On envoie la liste complète au template
    return render(request, "confirmation.html", {"articles": article_list ,'totals':total_panier,'len_panier':len_panier } )




# ------GESTION DE DE LA confirmationTION TOTAL DE LA COMMANDES------""


# prix_total_article cest la prix unitaire du produits fois la quantite prise
# prix_total_shop   cest la somme des prix total article le prix de la commande final

def traitmt_confirmation(request):

    paniers = request.session.get("id_article_shop_total", [])

     # appel a la fonction pour la taille du panier
    len_panier=taille_panier(request)


    if 'user_id' not in request.session:
        request.session['acces_confirmation']=True
        return redirect('connexion')
    
    if 'id_article_shop_total' not in request.session:
    
        return redirect("panier")
    else:

        user_id=request.session.get('user_id')
        #RECUPERATION DE LUSER QUI SHOP
        user_shop=Utilisateurs.objects.get(id=user_id)
        
        if request.method=="POST":
            nom_shop=request.POST.get('nom'," ").strip()
            prenom_shop=request.POST.get('prenom'," ").strip()
            telephone_shop=request.POST.get('phone'," ").strip()
            mail_shop=request.POST.get('email'," ").strip()
            Adresse_shop=request.POST.get('adresse'," ").strip()
            Departement_shop=request.POST.get('Etat'," ").strip()
            prix_total_shop=request.POST.get('prix total'," ").strip()
            type_paiement=request.POST.get('paiement'," ").strip()


            # INSERTION DE LA COMMANDE  ET INfOS-----

            command=Commandes.objects.create( client_shop=user_shop,  nom_shop=nom_shop,prenom_shop=prenom_shop,
            telephone_shop=telephone_shop,mail_shop=mail_shop,Adresse_shop=Adresse_shop,
            Departement_shop=Departement_shop,type_paiement=type_paiement, prix_total_shop=prix_total_shop ,len_articles=len_panier)

            # RECUPERTAION DE LA COMMANDE ------
            command_detail=Commandes.objects.get(id=command.id)

       
            prix_total_article=0


            
            #  RECUPERATION DES ARTICLE DE LA COMMANDE----
            for item in paniers:

                # RECUPERTAION DE LARTCLE CONCERNER-------
                article=Articles.objects.get(id=item['id'])

                prix_total_article = article.prix * int(item["quantite"])
                len_panier +=int(item['quantite'])
                # INSETION DES ARTCLES ET INFOS  LIEER A LA COMMANDES-----
               
                Commandes_item.objects.create(Commandes_shop=command_detail, article_shop=article,quantity_shop=item['quantite'] , prix_unitaire=article.prix,         prix_total_article=prix_total_article)
            
            #  SUPPRESION DU PANIER APRES CONFIRMATION DE LACJHAT------
            del request.session['id_article_shop_total']


    messages.success(request , "Votre commande a été enregistrée avec succès et sera traitée dans les plus brefs délais !")
    return redirect('commandes')





# -----------------------------GESTION DE LA CREATION DE CONNEXION----
# ---------------------------------------------------------------------

# GESTION DE LINSCRIPTION---------------------------
def inscription(request):

    
       # appel a la fonction pour la taille du panier
    len_panier=taille_panier(request)
    if request.method=="POST":
        # if not verifier_recaptcha(request):
        #     messages.error(request, "Vérification reCAPTCHA échouée.")
        #     return redirect('connexion')

        nom_prenom=request.POST.get("nom_prenom","").strip()
        email=request.POST.get("email","").strip()
        telephone=request.POST.get("telephone","").strip()
        mdp=request.POST.get("mdp","").strip()

        if Utilisateurs.objects.filter(mail=email).exists():
            messages.error(request,  "La valeur du champ adresse e-mail est déjà utilisée.")
            return redirect('inscription')
    
        else:
            mdp_hash=make_password(mdp)

            user=Utilisateurs.objects.create(nom_prenom=nom_prenom, mail=email, telephone=telephone, password=mdp_hash)

            request.session["user_id"]=user.id

            if  'acces_confirmation' in request.session:
                messages.success(request, 'Inscription reussie vous etes connecté !')
                del request.session['acces_confirmation']
                return redirect("confirmation")
            
            else:
             messages.success(request, 'Inscription reussie vous etes connecté !')
             return redirect("index")
        



    return render(request , 'inscription.html' , {'len_panier':len_panier})



# GESTION DE  LA CONNEXION------------------------

def connexion(request):
     # appel a la fonction pour la taille du panier
    len_panier=taille_panier(request)


    if request.method=="POST":

        # if not verifier_recaptcha(request):
        #     messages.error(request, "Vérification reCAPTCHA échouée.")
        #     return redirect('connexion')
        
        email=request.POST.get("email"," ").strip()
        mdpe=request.POST.get("mdp"," ").strip()

        user=Utilisateurs.objects.filter(mail=email).first()
        if user:
            if check_password(mdpe, user.password):
                request.session["user_id"]=user.id

                if 'acces_confirmation' in request.session:
                    messages.success(request, 'Connxion reussie vous etes connecté !')
                    del request.session['acces_confirmation']
                    return redirect("confirmation")
                
                else:
                     messages.success( request ,'Connxion reussie vous etes connecté !')
                     return redirect("index")
            

            

            else:
                messages.error(  request ,' Ces identifiants ne correspondent pas à nos enregistrements.')
                return redirect("connexion")
        else:
            messages.error( request ,' Ces identifiants ne correspondent pas à nos enregistrements.')
            return redirect("connexion")
    #  'recaptcha_site_key': settings.RECAPTCHA_PUBLIC_KEY





    return render(request , 'login.html' , {'len_panier':len_panier , 'recaptcha_site_key': settings.RECAPTCHA_PUBLIC_KEY})




# ===============GESTION DE LUSER=======================================

def user(request):
    if 'user_id' not in request.session:
        return redirect('connexion')
    else:
        user_id=request.session.get('user_id')
        user=Utilisateurs.objects.get(id=user_id)
        return render(request , 'user.html' , {'user':user, 'len_panier':taille_panier(request)})

def deconnexion(request):
    if 'user_id' not in request.session:
        return redirect('connexion')
    else:
        if request.method == "POST":
            request.session.flush() 
            return redirect('connexion')
        else:
            return redirect('user')

    
def supprimer_compte(request):
    if 'user_id' not in request.session:
        return redirect('connexion')
    else:
        if request.method == "POST":
            user_id=request.session.get('user_id')
            Utilisateurs.objects.filter(id=user_id).delete()
         
            request.session.flush()  
            messages.success(request, "Votre compte a été supprimé avec succès.")
            return redirect('connexion')
        else:
            return redirect('user')



def modifier_user(request):
    if 'user_id' not in request.session:
        return redirect('connexion')
    else:
        if request.method == 'POST':
            champ = request.POST.get('champ')
            user_id = request.session.get('user_id')
            user = Utilisateurs.objects.get(id=user_id)

            if champ == 'nom_prenom':
                valeur = request.POST.get('nom_prenom')
                Utilisateurs.objects.filter(id=user_id).update(nom_prenom=valeur)
                messages.success(request, 'Modification effectuée avec succès.')
                return redirect('user')

            elif champ == 'email':
                valeur = request.POST.get('email')
                if Utilisateurs.objects.filter(mail=valeur).exclude(id=user_id).exists():
                    messages.error(request, 'Cet email est déjà utilisé.')
                    return redirect('user')
                Utilisateurs.objects.filter(id=user_id).update(mail=valeur)
                messages.success(request, 'Modification effectuée avec succès.')
                return redirect('user')

            elif champ == 'telephone':
                valeur = request.POST.get('telephone')
                Utilisateurs.objects.filter(id=user_id).update(telephone=valeur)
                messages.success(request, 'Modification effectuée avec succès.')
                return redirect('user')

            elif champ == 'mdp':
                ancien_mdp = request.POST.get('ancien_mdp')
                nouveau_mdp = request.POST.get('mdp')
                # Vérifier l'ancien mot de passe
                if not check_password(ancien_mdp, user.password):
                    messages.error(request, 'Ancien mot de passe incorrect.')
                    return redirect('user')
                Utilisateurs.objects.filter(id=user_id).update(password=make_password(nouveau_mdp))
                messages.success(request, 'Modification effectuée avec succès.')

            return redirect('user')

    return redirect('user')



# ===========================---GESTION DE MOT DE PASSE OUBLIER  eEYT ENVOIE DU CODE A LEMAIL------------------------


 # fonction de  generation dun code et envoie mail concerné-----------
import secrets 
# ---------------------------------

# ======Generateur du mail de reinitialisation======================
def generate( request , email, user):
    code_send = ''.join(str(secrets.randbelow(10)) for _ in range(6))
    request.session['code_send']=code_send
    # print(request.session.get('code_send'))
                
    subject = "Code de réinitialisation - CYA Beauty Empire"
    
    html_message = f"""
    <div style="padding:20px; font-family:'Segoe UI',Roboto,Arial,sans-serif;">
    <div style="max-width:520px; margin:auto; background:#ffffff; border-radius:16px; overflow:hidden; box-shadow:0 4px 20px rgba(155,48,208,0.15);">

        <!-- Header -->
        <div style="background:f9f3ff; padding:20px 20px 16px 20px; text-align:center; border-bottom:3px solid #9B30D0;">
            <img src="https://i.postimg.cc/hjH4PmbG/1778010800118-removebg-preview.png" alt="Empire Beauty Skin" 
                style="height:90px; width:auto; object-fit:contain; display:block; margin:0 auto 10px auto; background:white; border-radius:8px">
            <p style="margin:0; color:#9B30D0; font-size:11px; letter-spacing:4px; text-transform:uppercase; font-weight:600;">
                Réinitialisation de mot de passe
            </p>
        </div>

        <!-- Content -->
        <div style="padding:32px 24px; text-align:center;">

            <p style="font-size:16px; color:#333; margin:0 0 6px 0;">
                Bonjour <strong style="color:#9B30D0;">{user}</strong> 
            </p>

            <p style="font-size:13px; color:#888; margin:0 0 28px 0;">
                Utilisez ce code pour réinitialiser votre mot de passe
            </p>

            <!-- Code Box -->
            <div style="background:#f9f3ff; border:2px dashed #9B30D0; border-radius:14px; padding:20px 16px; margin:0 auto 24px auto; max-width:280px;">
                <span style="font-size:26px; font-weight:700; letter-spacing:8px; color:#9B30D0; white-space:nowrap; display:block;">
                    {code_send}
                </span>
            </div>

            <!-- Warning -->
            <div style="background:#fff8e1; border-radius:10px; padding:12px 16px; margin:0 auto; max-width:340px;">
                <p style="margin:0; font-size:12px; color:#b45309;">
                    ⏱️ Ce code expire dans <strong>10 minutes</strong>
                </p>
            </div>

            <p style="font-size:12px; color:#aaa; margin:20px 0 0 0;">
                🔒 Ne partagez jamais ce code avec personne.
            </p>

        </div>

        <!-- Divider -->
        <div style="height:1px; background:linear-gradient(to right, transparent, #e0caf5, transparent); margin:0 24px;"></div>

        <!-- Footer -->
        <div style="background:#f9f3ff; padding:20px 24px; text-align:center;">
            <p style="margin:0 0 6px 0; font-size:13px; font-weight:700; color:#9B30D0;">
                Cya Beauty Empire
            </p>
            <p style="margin:0; font-size:11px; color:#aaa;">
                © 2026 Tous droits réservés
                &nbsp;·&nbsp;
                <a href="mailto:Beautyempireskin9@gmail.com" 
                style="color:#9B30D0; text-decoration:none;">
                    Beautyempireskin9@gmail.com
                </a>
            </p>
        </div>

    </div>
    </div>
    """

        
        
 
 
    try:
        email_msg = EmailMultiAlternatives(
            subject,
            "Votre client ne supporte pas HTML",
            settings.DEFAULT_FROM_EMAIL,
            [email]
        )
        email_msg.attach_alternative(html_message, "text/html")
        email_msg.send()
        return True  # ← succès

    except TimeoutError:
        messages.error(request, "Délai de connexion dépassé, réessayez .")
        return redirect('forgetpassword')
       

    except Exception as e:
        messages.error(request, f"Erreur lors de l'envoi : {str(e)}")
        return redirect('forgetpassword')

#   -----------------------------------------------------------   


# GESTION DE DES FOMULAIRE DU MOT DE PASSE OUBLIER ------



def forgetpassword(request):
     # appel a la fonction pour la taille du panier
    len_panier=taille_panier(request)


    if request.method=="POST":
        
        email=request.POST.get('mail',"").strip()
        request.session['email']=email
        if Utilisateurs.objects.filter(mail=email).exists():
                
                use=Utilisateurs.objects.get(mail=email)
                user=use.nom_prenom
                request.session['user']=user

                generate( request , email, user)
                return redirect ('codeconfirmation')
     
        else:
             messages.error(request ,"Aucun compte n'est associé à cette adresse e-mail. Veuillez réesayer")

             return redirect('forgetpassword')

    



    return render( request ,'forgetpassword.html' , {'len_panier':len_panier} )



def codeconfirmation(request):
     # appel a la fonction pour la taille du panier
    len_panier=taille_panier(request)


    if request.method=="POST":

        type_form=request.POST.get('type_form')
        if type_form=="send":

            c1=request.POST.get('c1')
            c2=request.POST.get('c2')
            c3=request.POST.get('c3')
            c4=request.POST.get('c4')
            c5=request.POST.get('c5')
            c6=request.POST.get('c6')
            code_enter=c1+c2+c3+c4+c5+c6
            code_send=request.session.get('code_send')
            
            if code_enter==code_send:
                del request.session['code_send']
                messages.success(request , "Le code est correct vous pouvez maintenant réinitialiser votre mot de passe")
            # ----suppression des session----
               
            else:
             messages.error( request ,'Le code est incorrect veuillez réssayer')
             return redirect ('codeconfirmation')
                
            
        if type_form=="update":

            mdp=request.POST.get('mdp')
            email=request.session.get('email')
            mdp_hash=make_password(mdp)
            
            

            Utilisateurs.objects.filter(mail=email).update(password=mdp_hash)
            
          
            del request.session['user']
            del request.session['email']
            messages.info(request , "Votre mot de passe a été réinitialisé avec succès vous pouvez maintenant vous connecter !")
  
            return redirect('connexion')
        
            

    return render(request, 'code_confirm.html' , {'len_panier':len_panier} )

# ---GESTION DE LENVOIE DU NOUVEAU CODE -----

def newcodeconfirm(request):

    email=request.session.get('email')
    user=request.session.get('user')
    generate(request , email, user)
    messages.info(request ,"Un nouveau code a été envoyé à votre adresse e-mail.")
    
    return redirect('codeconfirmation')


    
    


# =====================GESTION DES COMMANDES DE LUSER======================
def commandes(request):
     # appel a la fonction pour la taille du panier
    len_panier=taille_panier(request)

    
    if 'user_id' not in request.session:
        return redirect('connexion')
    user_id=request.session.get('user_id')

    # RECUPERATION DES COMMANDES ENCOURS----
    # ici on fait deux requete une pour les commande en cours et les commande terminier

    cmd_en_cours=Commandes.objects.filter(client_shop_id=user_id ,     statut_shop__in=[ "PAYER", "ATTENTE", "CONFIRMER"]).order_by("-id")
    cmd_terminer=Commandes.objects.filter(client_shop_id=user_id ,    statut_shop__in=["LIVRER", "ANNULER"]).order_by("-id")
    
    return render(request, "commandes.html" , {'cmd_en_cours':cmd_en_cours ,"cmd_terminer":cmd_terminer, 'len_panier':len_panier})


# ===========annuler commande=================

def annule_cmde(request):
    if request.method=="POST":
        cmd_id=request.POST.get("cmd_id")
        Commandes.objects.filter(id=cmd_id).update(statut_shop="ANNULER")
    return redirect ("commandes")






# ---================================GSTION DE LADMINISTRATION-=============================--------------------------------------------------------------

# ======connexiona admin=======================
def connexion_admin(request):
    if request.method=="POST":

        # if not verifier_recaptcha(request):
        #     messages.error(request, "Vérification reCAPTCHA échouée.")
        #     return redirect('connexion')

        email=request.POST.get("email"," ").strip()
        mdpe=request.POST.get("password"," ").strip()
        # if not verifier_recaptcha(request):
        #     messages.error(request, "Vérification reCAPTCHA échouée.")
        #     return redirect('connexion')

        user=Admin.objects.filter(mail_admin=email).first()
        if user:
            if check_password(mdpe, user.password_admin):
                request.session["admin_id"]=user.id

                messages.success( request ,'Connxion reussie vous etes connecté !')
                return redirect("dashboard")
            

            else:
                messages.error(  request ,' Ces identifiants ne correspondent pas à nos enregistrements.')
                return redirect("connexion-admin")
        else:
            messages.error( request ,' Ces identifiants ne correspondent pas à nos enregistrements.')
            return redirect("connexion-admin")

    return render(request , 'administration/connexion-admin.html')





# ======inscription admin=======================
def inscription_admin(request):
    if request.method=="POST":
        # if not verifier_recaptcha(request):
        #     messages.error(request, "Vérification reCAPTCHA échouée.")
        #     return redirect('connexion')


        nom=request.POST.get("nom","").strip()
        prenom=request.POST.get("prenom","").strip()
            
        email=request.POST.get("email","").strip()

        mdp=request.POST.get("mdp","").strip()
   
        if Admin.objects.filter(mail_admin=email).exists():
            messages.error(request,  "La valeur du champ adresse e-mail est déjà utilisée.")
            return redirect('connexion-admin')
    
        else:
            mdp_hash=make_password(mdp)

            user=Admin.objects.create(nom_admin=nom, prenom_admin=prenom, mail_admin=email, password_admin=mdp_hash)

            request.session["admin_id"]=user.id

            messages.success(request, 'Inscription reussie vous etes connecté !')
            return redirect("dashboard")

    return render(request , 'administration/connexion-admin.html')


def dashboard(request):


    if 'admin_id' not in request.session:
        return redirect('connexion-admin')
    else:
        admin=Admin.objects.get(id=request.session.get('admin_id'))
        from django.db.models import Sum
        cmde_total=Commandes.objects.count()
        cmde_attente=Commandes.objects.filter(statut_shop="ATTENTE").count()
        cmde_confirme=Commandes.objects.filter(statut_shop="CONFIRMER").count()
        cmde_livrer=Commandes.objects.filter(statut_shop="LIVRER").count()
        cmde_annuler=Commandes.objects.filter(statut_shop="ANNULER").count()
        revenu_total=Commandes.objects.filter(statut_shop="LIVRER").aggregate(total_revenu=Sum('prix_total_shop'))['total_revenu'] or 0
        pymt_ligne=Commandes.objects.filter(type_paiement="En ligne").count()
        pymt_livraison=Commandes.objects.filter(type_paiement="A la livraison").count()
        
        total_article=Articles.objects.count()  
        total_user=Utilisateurs.objects.count()




    return render(request , 'administration/index_admin.html' , {"cmde_total":cmde_total , "cmde_attente":cmde_attente , "cmde_confirme":cmde_confirme , "cmde_livrer":cmde_livrer , "cmde_annuler":cmde_annuler , "revenu_total":revenu_total , "pymt_ligne":pymt_ligne , "pymt_livraison":pymt_livraison , "total_article":total_article , "total_user":total_user , "admin":admin})


    

# ==============parametres admin=======================
    
def parametres(request):
    if 'admin_id' not in request.session:
        return redirect('connexion-admin')
    else:
        admin_id=request.session.get('admin_id')
        admin=Admin.objects.get(id=admin_id)
        return render(request , 'administration/parametre.html' , {'admin':admin})    
     
# ====deconnexion admin=======================

def deconnexion_admin(request):
    if 'admin_id' not in request.session:
        return redirect('connexion-admin')
    else:
        if request.method == "POST":
            request.session.flush() 
            return redirect('connexion-admin')
        else:
            return redirect('parametres')
        
# =======suppression admin=======================

def supprimer_compte_admin(request):
    if 'admin_id' not in request.session:
        return redirect('connexion-admin')
    else:
        if request.method == "POST":
            admin_id=request.session.get('admin_id')
            Admin.objects.filter(id=admin_id).delete()
         
            request.session.flush()  
            messages.success(request, "Votre compte a été supprimé avec succès.")
            return redirect('connexion-admin')
        else:
            return redirect('parametres')


# =====modifier les infos admin=======================

def modifier_info_admin(request):
    if 'admin_id' not in request.session:
        return redirect('connexion-admin')
    else:
        if request.method == 'POST':
            admin_id = request.session.get('admin_id')
            admin = Admin.objects.get(id=admin_id)

            admin.nom_admin    = request.POST.get('nom_admin',"").strip()
            admin.prenom_admin = request.POST.get('prenom_admin',"").strip()
            mail_admin   = request.POST.get('mail_admin',"").strip()

            if Admin.objects.filter(mail_admin=mail_admin).exclude(id=admin_id).exists():
                messages.error(request, 'Cet email est déjà utilisé.')
                return redirect('parametres')
            else:
                admin.mail_admin = mail_admin

            password = request.POST.get('password_admin',"").strip()
            if password:
                admin.password_admin = make_password(password)
            else:
                admin.password_admin = admin.password_admin  # Conserve le mot de passe actuel si aucun nouveau n'est fourni

            admin.save()
        messages.success(request, 'Modification effectuée avec succès.')
        return redirect('parametres')
# ======GESTION DE MOT DE PASSE ADMIN AOUBLIER ET ENVOIE DE CODE A LEMAIL=======================

def forgetpassword_admin(request):
    if request.method=="POST":
        
        email=request.POST.get('mail_admin',"").strip()
        
        if Admin.objects.filter(mail_admin=email).exists():
                request.session['email_admin']=email
                
                admin=Admin.objects.get(mail_admin=email)
                user_admin=admin.nom_admin +" "+  admin.prenom_admin
      
         

                request.session['admin']=user_admin

                generate( request , email, user_admin)
                return redirect ('codeconfirmation-admin')
     
        else:
             messages.error(request ,"Aucun compte  n'est associé à cette adresse e-mail. Veuillez réesayer")

             return redirect('forgetpassword-admin')

    return render(request, 'administration/forgetpassword_admin.html')



def codeconfirmation_admin(request):
    if request.method=="POST":

        type_form=request.POST.get('type_form')
        if type_form=="send":

            c1=request.POST.get('c1')
            c2=request.POST.get('c2')
            c3=request.POST.get('c3')
            c4=request.POST.get('c4')
            c5=request.POST.get('c5')
            c6=request.POST.get('c6')
            code_enter=c1+c2+c3+c4+c5+c6
            code_send=request.session.get('code_send')
            # print(code_enter)
            # print(code_send)
            
            if code_enter==code_send:
                del request.session['code_send']
                messages.success(request , "Le code est correct vous pouvez maintenant réinitialiser votre mot de passe")
            # ----suppression des session----
            else:
             messages.error( request ,'Le code est incorrect veuillez réssayer')

        
        if type_form=="update":

            mdp=request.POST.get('mdp')
            email=request.session.get('email_admin')
            mdp_hash=make_password(mdp)
            
            

            Admin.objects.filter(mail_admin=email).update(password_admin=mdp_hash)
            
          
            del request.session['admin']
            del request.session['email_admin']
  
            return redirect('connexion-admin')
    return render(request, 'administration/codeconfirmation_admin.html')
        
    
        
            

def newcodeconfirm_admin(request):

    email_admin=request.session.get('email_admin')
    user_admin=request.session.get('admin')
    generate(request , email_admin, user_admin)
    messages.info(request ,"Un nouveau code a été envoyé à votre adresse e-mail.")
    
    return redirect('codeconfirmation-admin')



# -==================--------ajouterarticle------------------------------
from decimal import Decimal
def ajouterarticle(request):

    if 'admin_id' not in request.session:
        return redirect('connexion-admin')
    else:
        if request.method=="POST":
            nom=request.POST.get('nom',"").strip()
            description=request.POST.get('description',"").strip()
            categorie=request.POST.get('categorie',"").strip()
            Quantite_diposnible = int (request.POST.get('Quantite_diposnible'))
            prix=Decimal(request.POST.get('prix'))
            photo=request.FILES.get('photo')


            if photo and photo.size > 2 * 1024 * 1024:  # 2 Mo en octets
                messages.error(request, "La taille du fichier est trop grande. Veuillez télécharger une image plus petite.")
                return redirect('ajouter-article')
             
            try:
                img = Image.open(photo)
                img.verify()
            except:
                messages.error(request, "Le fichier téléchargé n'est pas une image valide.")



            Articles.objects.create(Nom=nom , description=description, categories=categorie ,quantity_dispo=Quantite_diposnible,prix=prix,fichier=photo )
            
        

            messages.success(request, "Produit inseré avec succès")
            return redirect('ajouter-article')

    return render(request , "administration/ajouter-article.html")





# ================GESTION DES COMMANDES EN ATTENTES==========================================

def commandes_attente(request):
    if 'admin_id' not in request.session:
        return redirect('connexion-admin')
    else:   


        cmd1=Commandes.objects.filter(statut_shop="ATTENTE" ,type_paiement="A la livraison").order_by("-id")

        cmd2=Commandes.objects.filter(statut_shop="ATTENTE" ,type_paiement="En ligne").order_by("-id")

        total = cmd1.count() + cmd2.count()


    # GESTION DE LA CONFIRMATION DE LA COMMANDES---



        if request.method=="POST":
            if "confimer" in request.POST:
                cmd_id=request.POST.get("cmd_id")
                # recuperaion de la commande -----
                cmd_id=Commandes.objects.get(id=cmd_id)

                verify=[]
                msg=[]

                # on verifie si tout les produit on un stock diposnible pour la vente -------

                for product in cmd_id.commandes_eff.all():
                    if product.article_shop.quantity_dispo >= product.quantity_shop:
                        verify.append(1)
                        #1quand le produit es ecnore en quantite suffisante pour staisfaire la commande
                    
                    else:
                        verify.append(0)
                        # 0 quand le produit es en rupture de stock ou la quantite disponible est inferieur a la quantite requise pour staisfaire la commande
                        msg.append((product.article_shop.Nom, product.article_shop.quantity_dispo , product.quantity_shop))
                
                # print(verify)
                # on envoi un message pour alerter la rupture du produit -------

                if msg:
                    for nom, quantity, required_quantity in msg:
                        messages.success(request , f"Le produit '{nom}' est en rupture de stock. Quantité disponible : {quantity}, Quantité requise : {required_quantity}. Veuillez réapprovisionner ce produit pour confirmer la commande.")
                        


                
                # si tout les produit sont dipo on faire la mise a jour du stcok et on confirme la vente  -------
                if set(verify)=={1}:
                    for product in cmd_id.commandes_eff.all():

                        product.article_shop.quantity_dispo=product.article_shop.quantity_dispo-product.quantity_shop

                        Articles.objects.filter(id=product.article_shop_id).update(quantity_dispo=product.article_shop.quantity_dispo)
                        
                    Commandes.objects.filter(id=cmd_id.id).update(statut_shop="CONFIRMER")
                    messages.success(request , f"la commande de {cmd_id.nom_shop} {cmd_id.prenom_shop} a été confirmer avec succès !")
                    
                    verify=[]
                    msg=[]
                # print(verify)
                # print(msg)

        #    Annulation de la commande----------

            if "Annuler" in request.POST:
                cmd_id=request.POST.get("cmd_id")
                # recuperaion de la commande -----
                cmd_id=Commandes.objects.get(id=cmd_id)
                Commandes.objects.filter(id=cmd_id.id).update(statut_shop="ANNULER")
                messages.success(request , f"la commande de {cmd_id.nom_shop} {cmd_id.prenom_shop} a été annulée avec succès !")

                

    return render(request, 'administration/commandes_attente.html' , {"cmd1":cmd1  , "cmd2":cmd2 ,"total":total })




# ================GESTION DES COMMANDES CONFRIMER==========================================


def commandes_confirmees(request):
    if "admin_id" not in request.session:
        return redirect('connexion-admin')
    else:

        
    # ICI on fait deux requete une pour les commande confirmer ayant un statut de paiement a la livraison et 
    # une  une pour les commande confirmer et payer  ayant un statut de paiement en ligne

        cmd1=Commandes.objects.filter(statut_shop="CONFIRMER" ,type_paiement="A la livraison").order_by("-id")

        cmd2=Commandes.objects.filter(statut_shop__in=["CONFIRMER" , "PAYER"],type_paiement="En ligne").order_by("-id")
    
        total = cmd1.count() + cmd2.count()

    # gestion du formauliaire pour valider la livaison 

        if request.method=="POST":
                cmd_id=request.POST.get("cmd_id")
                # recuperaion de la commande -----
                cmd_id=Commandes.objects.get(id=cmd_id)
                Commandes.objects.filter(id=cmd_id.id).update(statut_shop="LIVRER")
                messages.success(request , f"la commande de {cmd_id.nom_shop} {cmd_id.prenom_shop} a été livrée avec succès !")


    return render(request, 'administration/commandes_confirmer.html' , {"cmd1":cmd1  , "cmd2":cmd2 ,"total":total })



# ====LA GESTION DES COMMANDES LIVRER==========================================
def commandes_livrees(request):
        if "admin_id" not in request.session:
            return redirect('connexion-admin')
        else:

            cmd1=Commandes.objects.filter(statut_shop="LIVRER" ,type_paiement="A la livraison").order_by("-id")
            cmd2=Commandes.objects.filter(statut_shop="LIVRER" ,type_paiement="En ligne").order_by("-id")
            total = cmd1.count() + cmd2.count()



        return render(request, 'administration/commandes_livrer.html' , {"cmd1":cmd1  , "cmd2":cmd2 ,"total":total })


# =============COMMANDES ANNULES===================


def commandes_annulees(request):
    if "admin_id" not in request.session:
        return redirect('connexion-admin')
    else:
        cmd1=Commandes.objects.filter(statut_shop="ANNULER" ,type_paiement="A la livraison").order_by("-id")
        cmd2=Commandes.objects.filter(statut_shop="ANNULER" ,type_paiement="En ligne").order_by("-id")
        total = cmd1.count() + cmd2.count()
        




    return render(request, 'administration/commandes_annuler.html' , {"cmd1":cmd1  , "cmd2":cmd2 ,"total":total })





# ==============LISTE DES USERS===========================
def liste_users(request):
    if "admin_id" not in request.session:
        return redirect('connexion-admin')
    else:

        users=Utilisateurs.objects.all().order_by("-id")

        from datetime import timedelta
        from django.utils import timezone

        date_limite = timezone.now() - timedelta(days=30)

        months_user = Utilisateurs.objects.filter(
            date_inscription__gte=date_limite
        ).count()

    

        return render(request , 'administration/clients.html' , {"users":users, "months_user":months_user})





# =============LISTES DES Articles===========================
def liste_articles(request):

    if 'admin_id' not in request.session:
        return redirect('connexion-admin')
    else:

        article=Articles.objects.all().order_by("-id")

        nbr_article_rupture=Articles.objects.filter(quantity_dispo__exact=0).count()
        nbr_article_stock=Articles.objects.filter(quantity_dispo__gt=0).count()

        return render(request, 'administration/article.html'  ,{"article":article , "nbr_article_rupture":nbr_article_rupture ,"nbr_article_stock":nbr_article_stock})




# ==========GSTION DES ARTICLES =================

def supprimer_article(request):
    if "admin_id" not in request.session:
        return redirect('connexion-admin')
    else:
        if request.method=="POST":
            id_article=request.POST.get("id_article")
            Articles.objects.filter(id=id_article).delete()
            messages.success(request, "Article supprimé avec succès")
            return redirect('liste-articles')



# ========MODIFIER ATICLE========================


def modifier_article(request):
    if "admin_id" not in request.session:
        return redirect('connexion-admin')
    else:
        if request.method == "POST":
            article = Articles.objects.get(id=request.POST['id'])
            article.Nom = request.POST['Nom']
            article.description = request.POST['description']
            article.categories = request.POST['categories']
            article.prix = Decimal(request.POST['prix'])
            article.quantity_dispo = request.POST['quantity_dispo']
        
            if request.FILES.get('photo'):
                #on verifie la taille du fichier
                if request.FILES['photo'].size > 2 * 1024 * 1024:  # 2 Mo en octets
                    messages.error(request, "La taille du fichier est trop grande. Veuillez télécharger une image plus petite.")
                    return redirect('liste-articles')
                # on verifie que le fichier est une image
                try:
                    img = Image.open(request.FILES['photo'])
                    img.verify()
                except:
                    messages.error(request, "Le fichier téléchargé n'est pas une image valide.")
                    return redirect('liste-articles')
                
                article.fichier = request.FILES['photo']
            
            article.save()
            messages.success(request, "Article modifié avec succès")
    return redirect('liste-articles')

# -------GESTION DU PAIEMENT------------------
import requests
from django.conf import settings

def payer(request):
    # Ajoute temporairement dans views.py tout en haut de la fonction payer
    # print("CLE:", settings.FEDAPAY_SECRET_KEY)
    if request.method == "POST":
        cmd_id = request.POST.get('cmd')

        try:
            cmd = Commandes.objects.get(id=cmd_id)

            if cmd.statut_shop == 'PAYER':
                messages.error(request, "Cette commande est déjà payée.")
                return redirect('panier')

            response = requests.post(
                'https://sandbox-api.fedapay.com/v1/transactions',
                headers={
                    'Authorization': f'Bearer {settings.FEDAPAY_SECRET_KEY}',
                    'Content-Type': 'application/json'
                },
                json={
                    'description': f'commande_{cmd_id}',
                    'amount': cmd.prix_total_shop,
                    'currency': {'iso': 'XOF'},
                    'callback_url': 'https://reprimand-savor-carless.ngrok-free.dev/webhook/',
                    'customer': {
                        'firstname': cmd.nom_shop,
                        'lastname': cmd.prenom_shop,
                        'email': cmd.mail_shop,
                    }
                }
            )

            data = response.json()
            # print("FEDAPAY RESPONSE:", data)  # ← regarde bien ce qui s'affiche

            # ✅ Vérifie le statut HTTP
            if response.status_code not in [200, 201]:
                raise Exception(f"FedaPay error {response.status_code}: {data}")

            # ✅ Récupère la transaction selon la vraie structure
            transaction = data.get('v1/transaction') or data.get('transaction')
            if not transaction:
                raise Exception(f"Structure inattendue: {data}")

            payment_url = transaction.get('payment_url')
            if not payment_url:
                raise Exception(f"Pas de payment_url dans: {transaction}")

            return redirect(payment_url)

        except Commandes.DoesNotExist:
            messages.error(request, "Commande introuvable.")
            return redirect('panier')

        except Exception as e:
            # print("ERREUR FEDAPAY:", str(e))
            # messages.error(request, f"Erreur : {str(e)}")
            messages.error(request, "Une erreur est survenue lors de la création de la transaction. Veuillez réessayer.")
            return redirect('panier')
        
    raise PermissionDenied


        


# --------GESTION DU webhook--------------
import json
import hmac
import hashlib
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.conf import settings
from .models import Commandes

@csrf_exempt
def webhook(request):
    if request.method == 'POST':
        try:
            payload_brut    = request.body
            signature_reçue = request.headers.get('X-Fedapay-Signature', '')

            # Rejeter si pas de signature
            if not signature_reçue:
                # print("Pas de signature, requête rejetée.")
                return JsonResponse({'error': 'Signature manquante'}, status=403)

            # Vérification signature
            parties   = dict(item.split('=', 1) for item in signature_reçue.split(','))
            timestamp = parties.get('t', '')
            signature = parties.get('s', '')

            message_à_signer = f"{timestamp}.{payload_brut.decode('utf-8')}"

            signature_calculée = hmac.new(
                key=settings.FEDAPAY_WEBHOOK_SECRET.encode('utf-8'),
                msg=message_à_signer.encode('utf-8'),
                digestmod=hashlib.sha256
            ).hexdigest()

            # print("SIGNATURE CALCULÉE:", signature_calculée)
            # print("SIGNATURE REÇUE S: ", signature)

            if not hmac.compare_digest(signature, signature_calculée):
                print("Signature invalide !")
                return JsonResponse({'error': 'Signature invalide'}, status=403)

            # print("Signature valide !")

            # Parser le payload
            data   = json.loads(payload_brut)
            event  = data['name']
            entity = data['entity']

            # print("EVENEMENT:", event)
            # print("ENTITY:   ", entity)

            # Extraire cmd_id depuis la description
            description = entity.get('description', '')
            # print("DESCRIPTION:", description)

            cmd_id = description.split('_')[-1]
            # print("CMD_ID EXTRAIT:", cmd_id)

            if not cmd_id:
                # print("Aucun cmd_id trouvé")
                return JsonResponse({'status': 'ok'})

            cmd = Commandes.objects.get(id=cmd_id)


            # Paiement approuvé
            if event == 'transaction.approved':

                #on met a jour le statut de la commande a payer et on enregistre les info du paiement dans la table paiement
                cmd.statut_shop = 'PAYER'
                cmd.save()

           
                cmdes=Commandes.objects.get(id=cmd_id)
                Paiement.objects.create(commande=cmdes , id_transaction=entity.get('id') , montant=entity.get('amount') ,numero = entity.get('payment_method', {}).get('number', ''))


                print(f"Commande {cmd_id} payée !")

            # Paiement refusé
            elif event == 'transaction.declined':
           
                # print(f"Commande {cmd_id} échouée !")
                pass

            # Paiement annulé
            elif event == 'transaction.canceled':
         
                # print(f"Commande {cmd_id} annulée !")
                pass

            # En attente
            elif event == 'transaction.pending':
                # print(f"Commande {cmd_id} en attente.")
                pass

            # Événement inconnu
            else:
                # print(f"Événement non géré : {event}")
                pass

        except Commandes.DoesNotExist:
            # print("Commande introuvable en BDD")
            return JsonResponse({'error': 'Commande introuvable'}, status=404)

        except Exception as e:
            # print("ERREUR WEBHOOK:", str(e))
            return JsonResponse({'error': str(e)}, status=500)

    return JsonResponse({'status': 'ok'})


# -----GESTION DE LAFFICHAGE DES  REPONSE SERVEURS---

def handel404( request , exception):  
    return render(request , '404.html')

def handel500( request  , exception):
    return render(request , '500.html')

def handel403( request , exception):
    return render(request , '403.html')

# # =============verification du recaptcha=======================
# import requests
# from django.conf import settings

# def verifier_recaptcha(request):
#     token = request.POST.get('g-recaptcha-response')
    
#     response = requests.post('https://www.google.com/recaptcha/api/siteverify', data={
#         'secret':settings.RECAPTCHA_PRIVATE_KEY,
#         'response': token,
#         'remoteip': request.META.get('REMOTE_ADDR')
#     })
    
#     result = response.json()
#     return result.get('success', False)




def confidentialite(request):
    return render(request, 'politiques/confidentialité.html')

def mentions_legales(request):
    return render(request, 'politiques/mentions_legales.html')

def cgv(request):
    return render(request, 'politiques/cgv.html')

