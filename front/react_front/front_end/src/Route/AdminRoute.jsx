import React, { useEffect, useState } from 'react';
import { Navigate, Outlet } from 'react-router-dom';
import { getRole } from "../service/auth_service/AuthService.js";



function AdminRoute() {
  const [role, setRole] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchRole = async () => {
      try {
        const fetchedRole = await getRole();
        setRole(fetchedRole);
      } catch (error) {
        console.error('Error fetching role:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchRole();
  }, []);

  if (loading) {
    return <div>Loading...</div>;
  }

  if (role !== "ADMIN") {
    return <Navigate to="/login" />;
  }

  return <Outlet />;
}

export default AdminRoute;
