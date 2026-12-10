use chrono::prelude::*;
use rayon::prelude::*;

// height: m, angle: degs, cam in px, returns 2d coords on ground in world coords
pub fn flatten(
    cam_height: f64,
    cam_angle: f64,
    view_width: f64,
    view_height: f64,
    fov: f64,
    coords: &Vec<(f64, f64, Option<DateTime<Utc>>)>,
) -> Vec<(f64, f64, Option<DateTime<Utc>>)> {
    let angle_rad = cam_angle.to_radians();

    let fov_rad = fov.to_radians();
    let half_fov = fov_rad / 2.0;

    let aspect_ratio = view_width / view_height;
    let vfov_rad = 2.0 * (half_fov.tan() / aspect_ratio).atan();
    let half_vfov = vfov_rad / 2.0;

    return coords
        .clone()
        .par_iter()
        .filter_map(|&(x, y, time)| {
            let ndc_x = (2.0 * x as f64 / view_width) - 1.0;
            let ndc_y = 1.0 - (2.0 * y as f64 / view_height);

            let ray_angle_x = ndc_x * half_fov;
            let ray_angle_y = ndc_y * half_vfov;

            let ray_pitch = angle_rad - ray_angle_y;

            if ray_pitch <= 0.0 {
                return None;
            }

            let forward_distance = cam_height / ray_pitch.tan();
            let lateral_distance = forward_distance * ray_angle_x.tan();

            Some((lateral_distance, forward_distance, time))
        })
        .collect::<Vec<(f64, f64, Option<DateTime<Utc>>)>>();
}

pub fn normalize(points: &Vec<(f64, f64)>) -> Vec<(f64, f64)> {
    let x_max = 640.0;
    let y_max = 480.0;

    points
        .iter()
        .map(|&(x, y)| (x / x_max, y / y_max))
        .collect()
}
