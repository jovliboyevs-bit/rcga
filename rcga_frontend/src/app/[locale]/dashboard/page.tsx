'use client';
import { authStore } from '@/store/authStore';
import { useRouter } from 'next/navigation';
import { useEffect } from 'react';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { User, FileText, Settings, LogOut } from 'lucide-react';

export default function Dashboard() {
  const { user, isAuthenticated, logout } = authStore();
  const router = useRouter();

  useEffect(() => {
    if (!isAuthenticated) router.push('/auth/login');
  }, [isAuthenticated]);

  if (!user) return null;

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        {/* Sidebar */}
        <aside className="space-y-2">
          <div className="p-4 bg-white border rounded-xl flex items-center gap-3 mb-4">
            <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center text-blue-600 font-bold">
              {user.first_name[0]}
            </div>
            <div>
              <p className="font-bold">{user.full_name}</p>
              <p className="text-xs text-slate-500 uppercase">{user.role}</p>
            </div>
          </div>
          <Button variant="ghost" className="w-full justify-start gap-2"><User size={18}/> Profil</Button>
          <Button variant="ghost" className="w-full justify-start gap-2"><FileText size={18}/> Mening nashrlarim</Button>
          <Button variant="ghost" className="w-full justify-start gap-2"><Settings size={18}/> Sozlamalar</Button>
          <Button variant="destructive" className="w-full justify-start gap-2 mt-10" onClick={logout}>
            <LogOut size={18}/> Chiqish
          </Button>
        </aside>

        {/* Main Content */}
        <main className="md:col-span-3 space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <Card className="bg-blue-600 text-white">
              <CardContent className="pt-6">
                <p className="text-blue-100 text-sm">Nashrlar soni</p>
                <p className="text-3xl font-bold">12 ta</p>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="pt-6">
                <p className="text-slate-500 text-sm">Umumiy ko'rishlar</p>
                <p className="text-3xl font-bold">1.2k</p>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="pt-6">
                <p className="text-slate-500 text-sm">Reyting</p>
                <p className="text-3xl font-bold">Top 5%</p>
              </CardContent>
            </Card>
          </div>

          <h2 className="text-xl font-bold mt-8">Oxirgi faolliklar</h2>
          <Card>
            <CardContent className="p-0">
              <div className="p-4 border-b text-sm">Siz "Artificial Intelligence in Uzbekistan" maqolasini yukladingiz.</div>
              <div className="p-4 border-b text-sm">"Beruniy Scholarship 2026" tadbiriga ro'yxatdan o'tdingiz.</div>
            </CardContent>
          </Card>
        </main>
      </div>
    </div>
  );
}