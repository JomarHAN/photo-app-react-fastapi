import { useState } from "react";
import { createPost } from "../services/api";

export default function PostForm({onPostCreated}){
    const [image, setImage] = useState(null)
    const [imagePreview, setImagePreview] = useState(null)
    const [caption, setCaption] = useState('')
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState('')

    const handleImageChange = (e) => {
        const file = e.target.files[0];
        if (file){
            setImage(file)
            setImagePreview(URL.createObjectURL(file))
            setError('')
        }
    }

    const handleSubmit = async (e) => {
        e.preventDefault()

        if (!image){
            setError('Please select an image')
            return
        }

        setLoading(true)
        setError('')

        try {
            const newPost = await createPost(image, caption)
            onPostCreated(newPost)

            // Reset form
            setImage(null)
            setImagePreview(null)
            setCaption('')
            e.target.reset()
        } catch (error) {
            setError(error.response?.data?.detail || "Failed to create post")
        } finally {
            setLoading(false)
        }
    }

    return (
        <div className="bg-white border border-gray-200 rounded-lg p-6 mb-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Create Post</h3>
          
          <form onSubmit={handleSubmit}>
            {error && (
              <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
                {error}
              </div>
            )}
    
            {/* Image Preview */}
            {imagePreview && (
              <div className="mb-4">
                <img
                  src={imagePreview}
                  alt="Preview"
                  className="max-h-64 rounded-lg object-cover"
                />
              </div>
            )}
    
            {/* File Input */}
            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Choose Image
              </label>
              <input
                type="file"
                accept="image/*"
                onChange={handleImageChange}
                className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-md file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"
              />
            </div>
    
            {/* Caption Input */}
            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Caption (optional)
              </label>
              <textarea
                value={caption}
                onChange={(e) => setCaption(e.target.value)}
                placeholder="Write a caption..."
                rows="3"
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-blue-500 focus:border-blue-500"
              />
            </div>
    
            {/* Submit Button */}
            <button
              type="submit"
              disabled={loading || !image}
              className="w-full bg-blue-600 text-white px-4 py-2 rounded-md font-medium hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? 'Posting...' : 'Post'}
            </button>
          </form>
        </div>
      );
}