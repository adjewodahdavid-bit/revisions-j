import {
  completeRevision as completeRevisionRequest,
  createCourse as createCourseRequest,
  deleteCourse as deleteCourseRequest,
  getCourse as getCourseRequest,
  getDashboard as getDashboardRequest,
  getSettings as getSettingsRequest,
  getTodayNotifications as getTodayNotificationsRequest,
  listCourses as listCoursesRequest,
  updateCourse as updateCourseRequest,
  updateSettings as updateSettingsRequest,
} from "./generated/sdk.gen";
import type { CoursePayload, SettingsPayload } from "./generated/types.gen";
import { unwrap } from "./unwrap";

export const fetchCourses = () =>
  unwrap(listCoursesRequest({ throwOnError: true }));

export const fetchCourse = (courseId: string) =>
  unwrap(
    getCourseRequest({ path: { course_id: courseId }, throwOnError: true })
  );

export const createCourse = (body: CoursePayload) =>
  unwrap(createCourseRequest({ body, throwOnError: true }));

export const updateCourse = (courseId: string, body: CoursePayload) =>
  unwrap(
    updateCourseRequest({
      path: { course_id: courseId },
      body,
      throwOnError: true,
    })
  );

export const deleteCourse = (courseId: string) =>
  unwrap(deleteCourseRequest({ path: { course_id: courseId }, throwOnError: true }));

export const completeRevision = (courseId: string, revisionId: string) =>
  unwrap(
    completeRevisionRequest({
      path: { course_id: courseId, revision_id: revisionId },
      throwOnError: true,
    })
  );

export const fetchDashboard = () =>
  unwrap(getDashboardRequest({ throwOnError: true }));

export const fetchTodayNotifications = () =>
  unwrap(getTodayNotificationsRequest({ throwOnError: true }));

export const fetchSettings = () =>
  unwrap(getSettingsRequest({ throwOnError: true }));

export const updateSettings = (body: SettingsPayload) =>
  unwrap(updateSettingsRequest({ body, throwOnError: true }));
