"use server";
import { z } from "zod";
import {loginService} from './auth';

const loginSchema = z.object({
  email: z.email({
    message: "Please enter a valid email address",
  }),
});

export async function loginAction(prevState: any, formData: FormData) {
  console.log("Login server action");
  const email = formData.get("email");

  const validatedFields = loginSchema.safeParse({
    email: email
  });

  if (!validatedFields.success) {    
    return {
      ...prevState,
      zodErrors: validatedFields.error.flatten().fieldErrors,
      apiErrors: null,
    };
  }

  const responseData = await loginService(validatedFields.data.email);

  if (!responseData) {
    return {
      ...prevState,
      apiErrors: null,
      zodErrors: null,
      errorMessage: "Ops! Something went wrong. Please try again.",
    };
  }

  if (responseData.error) {
    return {
      ...prevState,
      apiErrors: responseData.error,
      zodErrors: null,
      errorMessage: "Failed to Login.",
    };
  }

  return {
    ...prevState,
    zodErrors: null,
    apiErrors: null,
    errorMessage: null,
    successMessage: responseData.message,
  };

}

