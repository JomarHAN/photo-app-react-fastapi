import { useEffect, useState } from "react";
import { useAuth } from "../context/useAuth";
import { getPosts } from "../services/api";
import PostCard from "../components/PostCard";

export default function Profile(){
    const {user} = useAuth()
    const [posts, setPosts] = useState([])
    const [loading, setLoading] = useState(true)

    useEffect(()=>{
        if (user) {
            loadUserPosts()
        }
    },[user])

    const loadUserPosts = async () => {
        try{
            const data = await getPosts(0, 20, user.id)
            setPosts(data)
        } catch (error) {
            console.error('Error loading user posts:', error)
        } finally {
            setLoading(false)
        }
    }

    const handlePostDeleted = (postId) => {
        setPosts(posts.filter((p)=>p.id !== postId))
    }

    if (loading) {
        return (
            <div className="flex justify-center items-center min-h-screen">
            <div className="text-gray-600">Loading...</div>
            </div>
        );
    }

    return (
        <div className="max-w-4xl mx-auto px-4 py-8">
          {/* Profile Header */}
          <div className="bg-white border border-gray-200 rounded-lg p-8 mb-8">
            <div className="flex items-center space-x-6">
              {/* Avatar */}
              <div className="w-24 h-24 bg-blue-500 rounded-full flex items-center justify-center text-white text-4xl font-bold">
                {user?.username[0].toUpperCase()}
              </div>
    
              {/* User Info */}
              <div className="flex-1">
                <h1 className="text-2xl font-bold text-gray-900 mb-2">
                  {user?.username}
                </h1>
                {user?.full_name && (
                  <p className="text-gray-600 mb-2">{user.full_name}</p>
                )}
                <p className="text-gray-500 text-sm">{user?.email}</p>
    
                {/* Stats */}
                <div className="flex space-x-8 mt-4">
                  <div className="text-center">
                    <p className="font-semibold text-gray-900">{posts.length}</p>
                    <p className="text-gray-500 text-sm">Posts</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
    
          {/* User's Posts */}
          <div>
            <h2 className="text-xl font-semibold text-gray-900 mb-4">Your Posts</h2>
            {posts.length === 0 ? (
              <div className="text-center py-12 bg-white border border-gray-200 rounded-lg">
                <p className="text-gray-500">You haven't posted anything yet.</p>
              </div>
            ) : (
              <div>
                {posts.map((post) => (
                  <PostCard key={post.id} post={post} onDelete={handlePostDeleted} />
                ))}
              </div>
            )}
          </div>
        </div>
      );
    
}