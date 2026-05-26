--
-- PostgreSQL database dump
--

\restrict l9p67CDXa5mZo2xW5rb8HsfPrN4klDD83IwcNtf2jGY91CAOjAlspE0uexWXcgD

-- Dumped from database version 18.3
-- Dumped by pg_dump version 18.3

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: procurement; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.procurement (
    id integer NOT NULL,
    package_name text NOT NULL,
    budget_amount bigint NOT NULL,
    waste_potential_score double precision DEFAULT 0,
    work_description text,
    location text
);


ALTER TABLE public.procurement OWNER TO postgres;

--
-- Name: procurement_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.procurement_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.procurement_id_seq OWNER TO postgres;

--
-- Name: procurement_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.procurement_id_seq OWNED BY public.procurement.id;


--
-- Name: standard_price; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.standard_price (
    item_name text NOT NULL,
    item_category text,
    max_price bigint NOT NULL,
    min_specs text
);


ALTER TABLE public.standard_price OWNER TO postgres;

--
-- Name: procurement id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.procurement ALTER COLUMN id SET DEFAULT nextval('public.procurement_id_seq'::regclass);


--
-- Name: procurement procurement_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.procurement
    ADD CONSTRAINT procurement_pkey PRIMARY KEY (id);


--
-- PostgreSQL database dump complete
--

\unrestrict l9p67CDXa5mZo2xW5rb8HsfPrN4klDD83IwcNtf2jGY91CAOjAlspE0uexWXcgD

