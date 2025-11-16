#!/bin/bash

# --- 1. انتقلي لمجلد المشروع اللي فيه docker-compose.yml ---
cd /home/asmaa/odoo18/odoo_optical   # عدلي المسار على حسب مكان مشروعك

# --- 2. شغلي Odoo و PostgreSQL في الخلفية ---
docker compose up -d

# --- 3. عرض حالة الـ containers للتأكد من التشغيل ---
docker compose ps

# --- 4. تنبيه ---
echo "Odoo 18 شغال الآن على http://localhost:8070"
echo "استخدمي حساب admin/admin للدخول على قاعدة البيانات 'test'"
