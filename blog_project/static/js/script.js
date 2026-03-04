function likeItem(type, id) {
    fetch(`/like/${type}/${id}`, { 
        method: 'POST',
        headers: { 'Content-Type': 'application/json' }
    })
    .then(res => res.json())
    .then(data => {
        const element = document.getElementById(`${type}-likes-${id}`);
        if (element) element.innerText = data.likes;
    })
    .catch(error => console.error('Error:', error));
}

function toggleReplyForm(commentId) {
    const form = document.getElementById(`reply-form-${commentId}`);
    if (form) {
        form.style.display = form.style.display === 'none' ? 'flex' : 'none';
    }
}

// NEW FUNCTION: Handles sharing logic
function sharePost(title, id) {
    const url = window.location.origin + '/?search=' + encodeURIComponent(title);
    
    if (navigator.share) {
        navigator.share({
            title: title,
            text: `Read this blog post: ${title}`,
            url: url,
        }).catch((error) => console.log('Error sharing', error));
    } else {
        navigator.clipboard.writeText(url).then(() => {
            alert('Link copied to clipboard!');
        });
    }
}