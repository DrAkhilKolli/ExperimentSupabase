/**
 * Safely copy text to clipboard with fallback for restricted contexts
 * @param text - The text to copy
 * @returns Promise that resolves to true if successful, false otherwise
 */
export async function copyToClipboard(text: string): Promise<boolean> {
  try {
    // Try modern clipboard API first
    if (navigator.clipboard && navigator.clipboard.writeText) {
      await navigator.clipboard.writeText(text);
      return true;
    } else {
      // Fallback method for older browsers or restricted contexts
      return fallbackCopy(text);
    }
  } catch (err) {
    // If clipboard API fails due to permissions, try fallback
    return fallbackCopy(text);
  }
}

/**
 * Fallback copy method using textarea and execCommand
 * @param text - The text to copy
 * @returns boolean indicating success
 */
function fallbackCopy(text: string): boolean {
  try {
    const textArea = document.createElement('textarea');
    textArea.value = text;
    textArea.style.position = 'fixed';
    textArea.style.left = '-999999px';
    textArea.style.top = '-999999px';
    document.body.appendChild(textArea);
    textArea.focus();
    textArea.select();
    
    const successful = document.execCommand('copy');
    document.body.removeChild(textArea);
    
    return successful;
  } catch (err) {
    return false;
  }
}
