import smtplib
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import check_password
from django.core.files.storage import FileSystemStorage
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.contrib.auth.models import User, Group


# Create your views here.
# from myapp.models import Student, EventOrganaizer, Event, Booking, Complaint

from myapp.models import Student, EventOrganaizer, Event, Booking, Complaint, Review


def login_get_web(request):
    return render(request,'loginform.html')

@login_required(login_url='/myapp/login_get_web/')
def admin_home(request):
    a = Booking.objects.filter(date__lt=datetime.now().today())
    l = []
    n=""
    for i in a:
        n=Booking.objects.filter(id=i.id,status="Booked").count()

        l.append({
            'id': i.id,
            'photo':i.EVENT.photo,
            'name':i.EVENT.name,
            'oname':i.EVENT.EVENTORGANAIZER.name,
            'oemail':i.EVENT.EVENTORGANAIZER.email,
            'date': i.EVENT.description,
            'status':i.status,
            'n':n


        })
    return render(request,'admins/index.html',{'data':l})

@login_required(login_url='/myapp/login_get_web/')
def eventorgaiaser_home(request):
    a = Booking.objects.filter(date__lt=datetime.now().today(),EVENT__EVENTORGANAIZER__USER_id=request.user.id)
    l = []
    n = ""
    for i in a:
        n = Booking.objects.filter(id=i.id, status="Booked").count()

        l.append({
            'id': i.id,
            'photo': i.EVENT.photo,
            'name': i.EVENT.name,
            'oname': i.EVENT.EVENTORGANAIZER.name,
            'oemail': i.EVENT.EVENTORGANAIZER.email,
            'date': i.EVENT.description,
            'status': i.status,
            'n': n

        })
    return render(request,'EventOrganaizer/organaizerindex.html',{'data':l})

@login_required(login_url='/myapp/login_get_web/')
def student_home(request):
    from datetime import  datetime
    data=Event.objects.filter(date__gte=datetime.now().today())
    a = Booking.objects.all()
    l = []
    # n = ""
    for i in a:
        n = Booking.objects.filter(id=i.id, status="Booked").count()

        l.append({
            'id': i.id,
            'photo': i.EVENT.photo,
            'name': i.EVENT.name,
            'oname': i.EVENT.EVENTORGANAIZER.name,
            'oemail': i.EVENT.EVENTORGANAIZER.email,
            'date': i.EVENT.description,
            'status': i.status,
            'n': n

        })
    print(l)

    return render(request,'Student/studentindex.html',{'data':data,"data1":l})
------------LOGIN------------------
def web_login(request):
    email=request.POST['email']
    password=request.POST['password']
    if not email or not password:
        messages.warning(request,'email and password must be required')
        return redirect('/myapp/login_get_web/')
    check=authenticate(request,username=email,password=password)
    if check is not None:
        login(request,check)
        if check.groups.filter(name='admin').exists():
            messages.success(request, 'login successfull')
            return redirect('/myapp/admin_home/')
        elif check.groups.filter(name='Event_organizer').exists():
            messages.success(request, 'login successfull')
            return redirect('/myapp/eventorgaiaser_home/')
        elif check.groups.filter(name='Student').exists():
            messages.success(request, 'login successfull')
            return redirect('/myapp/student_home/')
        else:
            messages.warning(request, 'not valid')
            return redirect('/myapp/login_get_web/')
    else:
        messages.error(request,'Invalid email or password')
        return redirect('/myapp/login_get_web/')


def Registering(request):
    return render(request,'Registering.html')

--------STUD REG-----------------------
def student_signupGet(request):
    return render(request,'Student/studentSignup.html')
--------ORG REG------------------------
def Organaizer_signupGet(request):
    return render(request,'EventOrganaizer/OrganaizerSignup.html')


def Organaizer_signup(request):
    name = request.POST['name']
    email = request.POST['email']
    phone = request.POST['phone']
    place = request.POST['place']
    gender = request.POST['gender']
    city = request.POST['city']
    pincode = request.POST['pincode']
    state = request.POST['state']
    password = request.POST['password']
    photo = request.FILES['photo']

    fs=FileSystemStorage()
    date=datetime.now().strftime('%Y%m%d%H%M%S')+'.jpg'
    fs.save(date,photo)
    path=fs.url(date)

    a=User.objects.create_user(username=email,password=password)
    a.groups.add(Group.objects.get(name='Event_organizer'))

    obj=EventOrganaizer()
    obj.name=name
    obj.email=email
    obj.phone=phone
    obj.place=place
    obj.gender=gender
    obj.city=city
    obj.pincode=pincode
    obj.state=state
    obj.photo=path
    obj.USER=a
    obj.save()
    messages.success(request, 'signup successfull')
    return redirect('/myapp/login_get_web/')
####STUDPROFILE#####
@login_required(login_url='/myapp/login_get_web/')
def student_profile(request):
    obj = Student.objects.get(USER=request.user)
    return render(request, 'Student/studentProfile.html', {"student": obj})
#ORGPROFILE#
@login_required(login_url='/myapp/login_get_web/')
def organizer_profile(request):
    obj = EventOrganaizer.objects.get(USER=request.user)
    return render(request, 'EventOrganaizer/organizerProfile.html', {"organizer": obj})

@login_required(login_url='/myapp/login_get_web/')
def addEvent(request):
    return render(request,'EventOrganaizer/Add_event.html')

@login_required(login_url='/myapp/login_get_web/')
def addEventPost(request):
    name = request.POST['name']
    meeturl = request.POST['meeturl']
    description = request.POST['Description']
    eventtype = request.POST['eventtype']
    amount = request.POST['Amount']
    photo = request.FILES['photo']
    date=datetime.now().today()
    fs = FileSystemStorage()
    filename = datetime.now().strftime('%Y%m%d%H%M%S') + '.jpg'
    fs.save(filename, photo)
    path = fs.url(filename)

    if eventtype.lower() == "offline":
        meeturl = ""

    organizer = EventOrganaizer.objects.get(USER=request.user)

    obj = Event()
    obj.name = name
    obj.meeturl = meeturl
    obj.description = description
    obj.eventtype = eventtype
    obj.date = date
    obj.status = 'pending'
    obj.amount = amount
    obj.photo = path
    obj.EVENTORGANAIZER = organizer
    obj.save()
    messages.success(request, "Event added successfully!")
    return redirect('/myapp/organaizerViewEvent/')

@login_required(login_url='/myapp/login_get_web/')
def organaizerViewEvent(request):
    user=request.user.id
    a=Event.objects.filter(EVENTORGANAIZER__USER_id=user)
    return render(request, 'EventOrganaizer/ViewOrganaizerEvent.html',{'data':a})

@login_required(login_url='/myapp/login_get_web/')
def deleteEvent(request,id):
    Event.objects.get(id=id).delete()
    messages.success(request,'Event removed successfully!')
    return redirect('/myapp/organaizerViewEvent/')

@login_required(login_url='/myapp/login_get_web/')
def eventViewEdit(request,id):
    obj=Event.objects.get(id=id)
    return render(request,'EventOrganaizer/EditEvent.html',{'data':obj})

@login_required(login_url='/myapp/login_get_web/')
def eventEditPost(request):
    id = request.POST['id']
    name = request.POST['name']
    meeturl = request.POST['meeturl']
    description = request.POST['Description']
    eventtype = request.POST['eventtype']
    amount = request.POST['Amount']
    date = datetime.now().today()
    obj = Event.objects.get(id=id)

    if 'photo' in request.FILES:
        photo = request.FILES['photo']
        fs = FileSystemStorage()
        filename = datetime.now().strftime('%Y%m%d%H%M%S') + '.jpg'
        fs.save(filename, photo)
        path = fs.url(filename)
        obj.photo = path


    obj.name = name
    obj.meeturl = meeturl if eventtype == "online" else ""
    obj.description = description
    obj.eventtype = eventtype
    obj.date = date
    obj.amount = amount
    obj.save()
    messages.success(request, 'Event edited successfully!')
    return redirect('/myapp/organaizerViewEvent/')

@login_required(login_url='/myapp/login_get_web/')
def admin_view_events(request):
    events = Event.objects.all()
    return render(request, "admins/admin_view_events.html", {"events": events})

@login_required(login_url='/myapp/login_get_web/')
def approve_event(request, id):
    event = Event.objects.get(id=id)
    event.status = "approved"
    event.save()

