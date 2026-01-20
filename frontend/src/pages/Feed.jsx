import { useEffect, useState } from "react";
import { getPosts } from "../services/api";
import PostForm from "../components/PostForm";
import PostCard from "../components/PostCard";

export default function Feed(){
    const [posts, setPosts] = useState([])
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState('')

    useEffect(()=>{
        loadPosts()
    },[])

    const loadPosts = async () => {
        try {
            const data = await getPosts()
            setPosts(data)
        } catch (err) {
            setError('Failed to load posts')
            console.error('Error loading posts:', err)
        } finally {
            setLoading(false)
        }
    }

    const handlePostCreated = (newPost) => {
        setPosts([newPost, ...posts]);
    };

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
        <div className="max-w-2xl mx-auto px-4 py-8">
          {/* Post Creation Form */}
          <PostForm onPostCreated={handlePostCreated} />
    
          {/* Error Message */}
          {error && (
            <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
              {error}
            </div>
          )}
    
          {/* Posts Feed */}
          {posts.length === 0 ? (
            <div className="text-center py-12">
              <p className="text-gray-500 text-lg">No posts yet. Create the first one!</p>
            </div>
          ) : (
            <div>
              {posts.map((post) => (
                <PostCard key={post.id} post={post} onDelete={handlePostDeleted} />
              ))}
            </div>
          )}
        </div>
      );
}