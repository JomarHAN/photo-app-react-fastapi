import { useState } from "react";
import { useAuth } from "../context/useAuth";
import { deletePost, likePost, unlikePost } from "../services/api";
import CommentList from "./CommentList";

export default function PostCard({post, onDelete}){
    const {user} = useAuth()
    const [isLiked, setIsLiked] = useState(post.is_liked_by_current_user)
    const [likesCount, setLikesCount] = useState(post.likes_count)
    const [showComments, setShowComments] = useState(false)

    const handleLike = async () => {
        try {
            if(isLiked){
                await unlikePost(post.id)
                setLikesCount(likesCount - 1)
                setIsLiked(false)
            } else {
                await likePost(post.id)
                setLikesCount(likesCount + 1)
                setIsLiked(true)
            }
        } catch (error) {
            console.error("Failed to like/unlike post:", error)
        }
    }

    const handleDelete = async () => {
        if(window.confirm('Are you sure you want to delete this post?')){
            try {
                await deletePost(post.id)
                onDelete(post.id)
            } catch (error) {
                console.error("Failed to delete post:", error)
            }
        }
    }

    return (
        <div className="bg-white border border-gray-200 rounded-lg mb-6">
          {/* Post Header */}
          <div className="flex items-center justify-between p-4">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-blue-500 rounded-full flex items-center justify-center text-white font-bold">
                {post.author.username[0].toUpperCase()}
              </div>
              <div>
                <p className="font-semibold text-gray-900">{post.author.username}</p>
                <p className="text-xs text-gray-500">
                  {new Date(post.created_at).toLocaleDateString()}
                </p>
              </div>
            </div>
            {user?.id === post.user_id && (
              <button
                onClick={handleDelete}
                className="text-red-600 hover:text-red-800 text-sm font-medium"
              >
                Delete
              </button>
            )}
          </div>
    
          {/* Post Image */}
          <img
            src={post.image_url}
            alt={post.caption || 'Post'}
            className="w-full max-h-96 object-cover"
          />
    
          {/* Post Actions */}
          <div className="p-4">
            <div className="flex items-center space-x-4 mb-2">
              <button onClick={handleLike} className="focus:outline-none">
                {isLiked ? (
                  <svg className="w-6 h-6 text-red-600" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M3.172 5.172a4 4 0 015.656 0L10 6.343l1.172-1.171a4 4 0 115.656 5.656L10 17.657l-6.828-6.829a4 4 0 010-5.656z" clipRule="evenodd" />
                  </svg>
                ) : (
                  <svg className="w-6 h-6 text-gray-700 hover:text-gray-900" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
                  </svg>
                )}
              </button>
              <button
                onClick={() => setShowComments(!showComments)}
                className="focus:outline-none"
              >
                <svg className="w-6 h-6 text-gray-700 hover:text-gray-900" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
                </svg>
              </button>
            </div>
    
            {/* Likes Count */}
            <p className="font-semibold text-sm text-gray-900 mb-2">
              {likesCount} {likesCount === 1 ? 'like' : 'likes'}
            </p>
    
            {/* Caption */}
            {post.caption && (
              <p className="text-gray-900">
                <span className="font-semibold mr-2">{post.author.username}</span>
                {post.caption}
              </p>
            )}
    
            {/* Comments Count */}
            {post.comments_count > 0 && (
              <button
                onClick={() => setShowComments(!showComments)}
                className="text-gray-500 text-sm mt-2 hover:text-gray-700"
              >
                View all {post.comments_count} comments
              </button>
            )}
          </div>
    
          {/* Comments Section */}
          {showComments && <CommentList postId={post.id} />}
        </div>
      );
}