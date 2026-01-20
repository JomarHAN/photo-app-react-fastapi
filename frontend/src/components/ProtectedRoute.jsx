import { Navigate } from "react-router-dom";
import { useAuth } from "../context/useAuth";

export default function ProtectedRoute({children}){
    const {user, loading} = useAuth()

    if (loading) {
        return (
          <div className="flex justify-center items-center min-h-screen">
            <div className="text-gray-600">Loading...</div>
          </div>
        );
      }
    
      if (!user) {
        return <Navigate to="/login" replace />;
      }
    
      return children;
}