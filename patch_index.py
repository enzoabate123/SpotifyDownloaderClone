import re

with open('index.html', 'r') as f:
    content = f.read()

new_script = """
        // Simple button interaction
        const downloadBtn = document.querySelector('button.bg-primary-container');
        if (downloadBtn) {
            downloadBtn.addEventListener('click', async () => {
                const input = downloadBtn.previousElementSibling;
                const url = input.value;
                if (!url) {
                    input.placeholder = "Please enter a valid link first...";
                    input.classList.add('placeholder:text-error');
                    setTimeout(() => {
                        input.placeholder = "Paste Spotify Track, Playlist, or Album link here...";
                        input.classList.remove('placeholder:text-error');
                    }, 2000);
                    return;
                }

                // Change button state to loading
                const originalText = downloadBtn.innerHTML;
                downloadBtn.innerHTML = '<span class="material-symbols-outlined animate-spin">sync</span> Downloading...';
                downloadBtn.disabled = true;

                try {
                    const response = await fetch('/download', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify({ url: url })
                    });

                    if (!response.ok) {
                        const errorData = await response.json();
                        alert(`Error: ${errorData.error || 'Failed to download'}`);
                        return;
                    }

                    // Handle file download
                    const blob = await response.blob();
                    const downloadUrl = window.URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    a.style.display = 'none';
                    a.href = downloadUrl;

                    // Get filename from content-disposition header if available
                    const contentDisposition = response.headers.get('content-disposition');
                    let filename = 'download';
                    if (contentDisposition) {
                        const filenameMatch = contentDisposition.match(/filename="?([^"]+)"?/);
                        if (filenameMatch && filenameMatch.length === 2) {
                            filename = filenameMatch[1];
                        }
                    }

                    a.download = filename;
                    document.body.appendChild(a);
                    a.click();
                    window.URL.revokeObjectURL(downloadUrl);
                    document.body.removeChild(a);

                } catch (error) {
                    console.error('Download failed:', error);
                    alert('An unexpected error occurred.');
                } finally {
                    // Restore button state
                    downloadBtn.innerHTML = originalText;
                    downloadBtn.disabled = false;
                }
            });
        }
"""

old_script_pattern = r"// Simple button interaction(.*?)if \(!input\.value\) \{.*?\}\);\s*\}"

content = re.sub(old_script_pattern, new_script.strip(), content, flags=re.DOTALL)

with open('index.html', 'w') as f:
    f.write(content)
