

from celery import Celery
from source.mail import mail, create_message
from asgiref.sync import async_to_sync


c_app = Celery()

c_app.config_from_object('source.config')


#to mark a function as a celery task, create a decorator using the celery app instance
#now create a task
@c_app.task()
def send_email(recipients:list[str],subject:str,body:str):
    message = create_message(
        recipients=recipients,
        subject=subject,
        body=body
    )
    async_to_sync(mail.send_message)(message)
    print("Email Sent")


#celery task are not asynchronous so we use asgiref
#install asgiref -> pip install asgiref

#To run our tasks we have to run a celery-worker. a celery worker is a process
#thats going to run independent of our server and all its going to do is look for
#tasks that are present within the queue.
#to activate celery-worker, run celery -A source.celery_tasks.c_app worker
#(for windows add --pool=solo --loglevel=info)

#celery has graphical user interface that helps to see the progress of our task and
#other details about our celery workers -> pip install flower