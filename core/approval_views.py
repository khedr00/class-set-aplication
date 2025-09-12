from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render
from . import approval_store

@staff_member_required
def approval_queue_view(request):
    print("DEBUG >>> دخلنا عال approval_queue_view")
    pending = approval_store.list_pending()
    print("DEBUG pending =", pending)
    return render(request, 'admin/approval_queue.html', {'pending': pending})
