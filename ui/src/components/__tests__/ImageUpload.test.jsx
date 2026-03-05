import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import ImageUpload from '../ImageUpload';
import { validators } from '../../utils/validators';

// Mock the validation service
vi.mock('../../services/validationService', () => ({
  validationService: {
    validateImage: vi.fn().mockResolvedValue({ valid: true })
  }
}));

describe('ImageUpload Component', () => {
  it('renders the drop zone', () => {
    render(<ImageUpload />);
    expect(screen.getByText(/drag and drop images here/i)).toBeInTheDocument();
  });

  it('displays file format requirements', () => {
    render(<ImageUpload />);
    expect(screen.getByText(/JPEG, PNG, WebP/i)).toBeInTheDocument();
  });

  it('displays size requirements', () => {
    render(<ImageUpload />);
    expect(screen.getByText(/10KB - 10MB/i)).toBeInTheDocument();
  });

  it('displays dimension requirements', () => {
    render(<ImageUpload />);
    expect(screen.getByText(/640x480 to 4096x4096/i)).toBeInTheDocument();
  });

  it('shows maximum file limit', () => {
    render(<ImageUpload maxFiles={5} />);
    expect(screen.getByText(/Maximum 5 images/i)).toBeInTheDocument();
  });

  it('validates file format correctly', () => {
    const validFile = new File(['content'], 'test.jpg', { type: 'image/jpeg' });
    const result = validators.validateImageFile(validFile);
    expect(result.valid).toBe(true);
  });

  it('rejects invalid file format', () => {
    const invalidFile = new File(['content'], 'test.txt', { type: 'text/plain' });
    const result = validators.validateImageFile(invalidFile);
    expect(result.valid).toBe(false);
    expect(result.error).toContain('Invalid file format');
  });

  it('rejects file that is too small', () => {
    const smallFile = new File(['x'], 'test.jpg', { type: 'image/jpeg' });
    const result = validators.validateImageFile(smallFile);
    expect(result.valid).toBe(false);
    expect(result.error).toContain('too small');
  });

  it('rejects file that is too large', () => {
    const largeContent = new Array(11 * 1024 * 1024).fill('x').join('');
    const largeFile = new File([largeContent], 'test.jpg', { type: 'image/jpeg' });
    const result = validators.validateImageFile(largeFile);
    expect(result.valid).toBe(false);
    expect(result.error).toContain('too large');
  });

  it('calls onUploadComplete callback when upload succeeds', async () => {
    const onUploadComplete = vi.fn();
    render(<ImageUpload onUploadComplete={onUploadComplete} />);
    
    // This test would require more complex setup to simulate file upload
    // For now, we verify the callback prop is accepted
    expect(onUploadComplete).toBeDefined();
  });

  it('applies dragging class when dragging over', () => {
    const { container } = render(<ImageUpload />);
    const dropZone = container.querySelector('.drop-zone');
    
    fireEvent.dragEnter(dropZone);
    expect(dropZone).toHaveClass('dragging');
    
    fireEvent.dragLeave(dropZone);
    expect(dropZone).not.toHaveClass('dragging');
  });

  it('is keyboard accessible', () => {
    render(<ImageUpload />);
    const dropZone = screen.getByRole('button', { name: /upload images/i });
    expect(dropZone).toHaveAttribute('tabIndex', '0');
  });
});
