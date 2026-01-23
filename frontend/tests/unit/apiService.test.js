// Basic test for API service
import ApiService from '../src/services/api';

// Mock localStorage
const mockLocalStorage = (() => {
  let store = {};

  return {
    getItem: (key) => store[key] || null,
    setItem: (key, value) => {
      store[key] = value.toString();
    },
    removeItem: (key) => {
      delete store[key];
    },
    clear: () => {
      store = {};
    }
  };
})();

Object.defineProperty(window, 'localStorage', {
  value: mockLocalStorage,
});

describe('ApiService', () => {
  beforeEach(() => {
    // Reset localStorage mock before each test
    localStorage.clear();

    // Mock fetch
    global.fetch = jest.fn();
  });

  afterEach(() => {
    // Clean up mock after each test
    jest.resetAllMocks();
  });

  test('should add auth token to headers when available', async () => {
    // Arrange
    const token = 'mock-token';
    localStorage.setItem('auth_token', token);

    const mockResponse = { id: 1, title: 'Test Todo' };
    fetch.mockResolvedValueOnce({
      ok: true,
      json: async () => mockResponse,
    });

    // Act
    const result = await ApiService.getTodo(1);

    // Assert
    expect(fetch).toHaveBeenCalledWith(
      expect.any(String),
      expect.objectContaining({
        headers: expect.objectContaining({
          Authorization: `Bearer ${token}`,
        }),
      })
    );
    expect(result).toEqual(mockResponse);
  });

  test('should not add auth token to headers when not available', async () => {
    // Arrange
    const mockResponse = { id: 1, title: 'Test Todo' };
    fetch.mockResolvedValueOnce({
      ok: true,
      json: async () => mockResponse,
    });

    // Act
    const result = await ApiService.getTodo(1);

    // Assert
    expect(fetch).toHaveBeenCalledWith(
      expect.any(String),
      expect.not.objectContaining({
        headers: expect.objectContaining({
          Authorization: expect.any(String),
        }),
      })
    );
    expect(result).toEqual(mockResponse);
  });

  test('should handle API errors', async () => {
    // Arrange
    const errorMessage = 'Something went wrong';
    fetch.mockResolvedValueOnce({
      ok: false,
      json: async () => ({ detail: errorMessage }),
    });

    // Act & Assert
    await expect(ApiService.getTodo(1)).rejects.toThrow(errorMessage);
  });
});