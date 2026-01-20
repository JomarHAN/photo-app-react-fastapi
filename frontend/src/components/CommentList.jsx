import { useEffect, useState } from "react";
import { useAuth } from "../context/useAuth";
import { createComment, deleteComment, getComments } from "../services/api";

export default function CommentList({postId}){
    const {user} = useAuth()
    const [comments, setComments] = useState([])
    const [newComment, setNewComment] = useState('')
    const [loading, setLoading] = useState(false)

    useEffect(() => {
        loadComments()
    },[postId])

    const loadComments = async () => {
        try{
            const data = await getComments(postId)
            setComments(data)
        } catch (error){
            console.error("Failed to load comments:", error)
        }
    }

    const handleSubmit = async (e) => {
        e.preventDefault();
        if (!newComment.trim()) return

        setLoading(true)
        try {
            const comment = await createComment(postId, newComment)
            setComments([...comments, comment])
            setNewComment('')
        } catch (error) {
            console.error('Error creating comment:', error)
        } finally {
            setLoading(false)
        }
    }

    const handleDelete = async (commentId) => {
        try {
            await deleteComment(commentId);
            setComments(comments.filter((c)=>c.id !== commentId))
        } catch (error){
            console.error('Error deleting comment:', error)
        }
    }

    return (
        <div className="border-t border-gray-200 px-4 py-3">
          {/* Comments List */}
          <div className="space-y-2 mb-3 max-h-64 overflow-y-auto">
            {comments.map((comment) => (
              <div key={comment.id} className="flex justify-between items-start">
                <p className="text-sm text-gray-700">
                  <span className="mr-2 text-gray-900 font-bold">{comment.author.username}:</span>
                  {comment.content}
                </p>
                {user?.id === comment.user_id && (
                  <button
                    onClick={() => handleDelete(comment.id)}
                    className="text-red-600 hover:text-red-800 text-xs ml-2"
                  >
                    Delete
                  </button>
                )}
              </div>
            ))}
          </div>
    
          {/* Add Comment Form */}
          <form onSubmit={handleSubmit} className="flex space-x-2">
            <input
              type="text"
              value={newComment}
              onChange={(e) => setNewComment(e.target.value)}
              placeholder="Add a comment..."
              className="flex-1 px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
            />
            <button
              type="submit"
              disabled={loading || !newComment.trim()}
              className="bg-blue-600 text-white px-4 py-2 rounded-md text-sm font-medium hover:bg-blue-700 disabled:opacity-50"
            >
              Post
            </button>
          </form>
        </div>
      );
}