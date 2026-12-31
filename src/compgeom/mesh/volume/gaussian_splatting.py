from __future__ import annotations
import numpy as np
from typing import List, Tuple, Optional
from compgeom.kernel import Point3D

class GaussianSplatRenderer:
    """
    Minimalist implementation of 3D Gaussian Splatting (SIGGRAPH 2023).
    Includes the 3D-to-2D projection and alpha-blending rasterization.
    """
    def __init__(self, means: np.ndarray, scales: np.ndarray, rotations: np.ndarray, opacities: np.ndarray, colors: np.ndarray):
        """
        means: (N, 3)
        scales: (N, 3)
        rotations: (N, 4) quaternions (w, x, y, z)
        opacities: (N, 1)
        colors: (N, 3) RGB or SH coefficients
        """
        arrays = [np.asarray(value, dtype=float) for value in
                  (means, scales, rotations, opacities, colors)]
        if arrays[0].ndim != 2 or arrays[0].shape[1] != 3:
            raise ValueError("means must have shape (N, 3)")
        n = arrays[0].shape[0]
        expected = ((n, 3), (n, 4), (n, 1), (n, 3))
        for value, shape, name in zip(arrays[1:], expected, ("scales", "rotations", "opacities", "colors")):
            if value.shape != shape:
                raise ValueError(f"{name} must have shape {shape}")
        self.means, self.scales, self.rotations, self.opacities, self.colors = arrays
        self.num_gaussians = n

    def _get_covariance_3d(self) -> np.ndarray:
        """Computes the 3D covariance matrix Sigma = R S S^T R^T."""
        # This is a vectorized implementation for all N Gaussians
        # 1. Scaling matrix S
        S = np.zeros((self.num_gaussians, 3, 3))
        for i in range(3):
            S[:, i, i] = np.exp(self.scales[:, i]) # usually stored in log space
            
        # 2. Rotation matrix R from quaternions
        R = self._quaternion_to_matrix(self.rotations)
        
        # 3. M = R * S
        M = R @ S
        
        # 4. Sigma = M * M^T
        Sigma = M @ M.transpose(0, 2, 1)
        return Sigma

    def _quaternion_to_matrix(self, q: np.ndarray) -> np.ndarray:
        """Converts N quaternions to N 3x3 rotation matrices."""
        norms = np.linalg.norm(q, axis=1, keepdims=True)
        if np.any(norms == 0):
            raise ValueError("rotation quaternions must be non-zero")
        q = q / norms
        w, x, y, z = q[:, 0], q[:, 1], q[:, 2], q[:, 3]
        R = np.zeros((self.num_gaussians, 3, 3))
        R[:, 0, 0] = 1 - 2*y**2 - 2*z**2
        R[:, 0, 1] = 2*x*y - 2*w*z
        R[:, 0, 2] = 2*x*z + 2*w*y
        R[:, 1, 0] = 2*x*y + 2*w*z
        R[:, 1, 1] = 1 - 2*x**2 - 2*z**2
        R[:, 1, 2] = 2*y*z - 2*w*x
        R[:, 2, 0] = 2*x*z - 2*w*y
        R[:, 2, 1] = 2*y*z + 2*w*x
        R[:, 2, 2] = 1 - 2*x**2 - 2*y**2
        return R

    def render(self, view_matrix: np.ndarray, proj_matrix: np.ndarray, width: int, height: int) -> np.ndarray:
        """
        Renders the Gaussians to an image.
        view_matrix: (4, 4) world-to-camera
        proj_matrix: (4, 4) camera-to-clip
        """
        # 1. Transform means to camera coordinates
        means_homo = np.concatenate([self.means, np.ones((self.num_gaussians, 1))], axis=1)
        means_cam = (view_matrix @ means_homo.T).T
        
        # 2. Project to screen space
        means_clip = (proj_matrix @ means_cam.T).T
        means_ndc = means_clip[:, :3] / means_clip[:, 3:4]
        
        # Filter Gaussians behind the camera
        mask = means_cam[:, 2] > 0.1
        
        if width <= 0 or height <= 0:
            raise ValueError("width and height must be positive")
        image = np.zeros((height, width, 3), dtype=float)
        transmittance = np.ones((height, width), dtype=float)
        valid = mask & np.isfinite(means_ndc).all(axis=1)
        covariance = self._get_covariance_3d()
        # A conservative screen-space radius from the largest world-space
        # standard deviation. This is an inexpensive, stable EWA-like proxy.
        radii = 3.0 * np.sqrt(np.maximum(np.linalg.eigvalsh(covariance).max(axis=1), 1e-12))
        order = np.argsort(means_cam[:, 2])
        yy, xx = np.mgrid[0:height, 0:width]
        for idx in order:
            if not valid[idx] or means_cam[idx, 2] <= 0:
                continue
            cx = (means_ndc[idx, 0] * 0.5 + 0.5) * (width - 1)
            cy = (1.0 - (means_ndc[idx, 1] * 0.5 + 0.5)) * (height - 1)
            radius = max(0.5, radii[idx] / means_cam[idx, 2] * max(width, height))
            support = (xx - cx) ** 2 + (yy - cy) ** 2 <= radius * radius
            if not np.any(support):
                continue
            weight = np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2.0 * radius * radius))
            alpha = np.clip(self.opacities[idx, 0] * weight, 0.0, 1.0) * support
            contribution = transmittance * alpha
            image += contribution[..., None] * np.clip(self.colors[idx], 0.0, 1.0)
            transmittance *= 1.0 - alpha
        return np.clip(image, 0.0, 1.0)

class GaussianSplatOptimizer:
    """
    Optimizes Gaussian parameters using Gradient Descent.
    """
    def step(self, renderer: GaussianSplatRenderer, target_image: np.ndarray):
        target = np.asarray(target_image, dtype=float)
        if target.ndim != 3 or target.shape[2] != 3:
            raise ValueError("target_image must have shape (H, W, 3)")
        # A deterministic NumPy fallback: adjust the global opacity scale in
        # the direction indicated by the image residual and return MSE.
        rendered = renderer.render(np.eye(4), np.eye(4), target.shape[1], target.shape[0])
        error = target - rendered
        renderer.opacities[:] = np.clip(renderer.opacities + 0.05 * error.mean(), 0.0, 1.0)
        return float(np.mean(error * error))
